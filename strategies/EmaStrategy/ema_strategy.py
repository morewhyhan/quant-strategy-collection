# pragma pylint: disable=missing-docstring, invalid-name, pointless-string-statement
# flake8: noqa: F401
# isort: skip_file
# --- Do not remove these imports ---
import numpy as np
import pandas as pd
from datetime import datetime, timedelta, timezone
from pandas import DataFrame
from typing import Optional, Union

from freqtrade.strategy import (
    IStrategy,
    Trade,
    Order,
    PairLocks,
    informative,
    BooleanParameter,
    CategoricalParameter,
    DecimalParameter,
    IntParameter,
    RealParameter,
    timeframe_to_minutes,
    timeframe_to_next_date,
    timeframe_to_prev_date,
    merge_informative_pair,
    stoploss_from_absolute,
    stoploss_from_open,
)

import talib.abstract as ta
from technical import qtpylib


class EmaStrategy(IStrategy):
    """
    EMA crossover filtered by ADX.

    Entry : fast EMA crosses over/under slow EMA while ADX > threshold (trending market).
    Exit  : opposite EMA crossover, or ATR trailing stop.

    Position sizing : risk_pct * portfolio / (ATR * atr_mult) units per trade.
    Stoploss        : ATR-based trailing stop that ratchets in the direction of the trade.
                      freqtrade's adjust_stop_loss ensures the stop only tightens.
    """

    INTERFACE_VERSION = 3

    can_short: bool = True

    minimal_roi = {"0": 0.20}

    # Hard cap from entry price; must match the stoploss_from_open value in custom_stoploss.
    # freqtrade uses this as its own safety floor on top of the custom stop.
    stoploss = -0.15

    trailing_stop = False
    use_custom_stoploss = True

    timeframe = "1d"

    process_only_new_candles = True

    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False

    # EMA(300) needs 300 candles of warmup; set 400 for safety
    startup_candle_count: int = 400

    # --- Hyperoptable parameters ---

    # EMA crossover — defaults to classic golden/death cross (50/200)
    ema_fast = IntParameter(10, 100, default=50, space="buy", optimize=True, load=True)
    ema_slow = IntParameter(50, 300, default=200, space="buy", optimize=True, load=True)

    # ADX filter — lowered default and floor to allow less-trending markets
    adx_period = IntParameter(10, 25, default=14, space="buy", optimize=True, load=True)
    adx_threshold = DecimalParameter(
        5.0, 35.0, default=20.0, decimals=1, space="buy", optimize=True, load=True
    )

    # ATR — shared by stoploss and position sizing
    atr_period = IntParameter(7, 28, default=14, space="buy", optimize=True, load=True)
    atr_mult = DecimalParameter(
        3.0, 6.0, default=3.0, decimals=1, space="buy", optimize=True, load=True
    )

    # Risk fraction of total equity per trade
    risk_pct = DecimalParameter(
        0.005, 0.03, default=0.01, decimals=3, space="buy", optimize=True, load=True
    )

    order_types = {
        "entry": "limit",
        "exit": "limit",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }

    order_time_in_force = {"entry": "GTC", "exit": "GTC"}

    plot_config = {
        "main_plot": {
            "ema_fast": {"color": "blue"},
            "ema_slow": {"color": "orange"},
        },
        "subplots": {
            "ADX": {
                "adx": {"color": "purple"},
            },
            "ATR": {
                "atr": {"color": "teal"},
            },
        },
    }

    # ------------------------------------------------------------------
    # Indicators
    # ------------------------------------------------------------------

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["ema_fast"] = ta.EMA(dataframe, timeperiod=self.ema_fast.value)
        dataframe["ema_slow"] = ta.EMA(dataframe, timeperiod=self.ema_slow.value)
        dataframe["adx"] = ta.ADX(dataframe, timeperiod=self.adx_period.value)
        dataframe["atr"] = ta.ATR(dataframe, timeperiod=self.atr_period.value)
        return dataframe

    # ------------------------------------------------------------------
    # Entry / exit signals
    # ------------------------------------------------------------------

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (
                qtpylib.crossed_above(dataframe["ema_fast"], dataframe["ema_slow"])
                & (dataframe["adx"] > self.adx_threshold.value)
                & (dataframe["volume"] > 0)
            ),
            "enter_long",
        ] = 1

        dataframe.loc[
            (
                qtpylib.crossed_below(dataframe["ema_fast"], dataframe["ema_slow"])
                & (dataframe["adx"] > self.adx_threshold.value)
                & (dataframe["volume"] > 0)
            ),
            "enter_short",
        ] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # Reverse crossover closes the trade; the ATR stop handles premature exits.
        dataframe.loc[
            (
                qtpylib.crossed_below(dataframe["ema_fast"], dataframe["ema_slow"])
                & (dataframe["volume"] > 0)
            ),
            "exit_long",
        ] = 1

        dataframe.loc[
            (
                qtpylib.crossed_above(dataframe["ema_fast"], dataframe["ema_slow"])
                & (dataframe["volume"] > 0)
            ),
            "exit_short",
        ] = 1

        return dataframe

    # ------------------------------------------------------------------
    # ATR-based position sizing
    # ------------------------------------------------------------------

    def custom_stake_amount(
        self,
        current_time: datetime,
        current_rate: float,
        proposed_stake: float,
        min_stake: Optional[float],
        max_stake: float,
        leverage: float,
        entry_tag: Optional[str],
        side: str,
        **kwargs,
    ) -> float:
        pair = kwargs.get("pair")
        if not pair or not self.dp:
            return proposed_stake

        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if len(dataframe) == 0:
            return proposed_stake

        atr = dataframe.iloc[-1]["atr"]
        if not atr or atr <= 0:
            return proposed_stake

        try:
            total_equity = self.wallets.get_total_stake_amount()
        except Exception:
            return proposed_stake

        # Risk n% of equity per trade: units = risk_dollar / stop_distance
        # stake (quote) = units * price = risk_pct * equity * price / (ATR * atr_mult)
        stop_distance = atr * self.atr_mult.value
        stake = self.risk_pct.value * total_equity * current_rate / stop_distance

        min_s = min_stake if min_stake is not None else 0.0
        return float(np.clip(stake, min_s, max_stake))

    # ------------------------------------------------------------------
    # ATR trailing stop — ratchets with price; freqtrade enforces tightening
    # ------------------------------------------------------------------

    def custom_stoploss(
        self,
        pair: str,
        trade: Trade,
        current_time: datetime,
        current_rate: float,
        current_profit: float,
        after_fill: bool = False,
        **kwargs,
    ) -> float:
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if len(dataframe) == 0:
            return self.stoploss

        atr = dataframe.iloc[-1]["atr"]
        if not atr or atr <= 0:
            return self.stoploss

        distance = atr * self.atr_mult.value

        if trade.is_short:
            stop_price = current_rate + distance
        else:
            stop_price = current_rate - distance

        atr_sl = stoploss_from_absolute(stop_price, current_rate, is_short=trade.is_short)

        # Hard cap: never lose more than 15% from entry price regardless of how far
        # price has moved. stoploss_from_open returns a current-rate-relative percentage
        # that, if applied, keeps the total loss from entry ≤ 15%.
        entry_cap = stoploss_from_open(
            -0.15, current_profit, is_short=trade.is_short, leverage=trade.leverage
        )

        return max(atr_sl, entry_cap)
