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


class KamaWeeklyStrategy(IStrategy):
    """
    Multi-timeframe strategy designed for a single instrument.

    Trend filter  : KAMA on the weekly chart (price above/below KAMA gates long/short)
    Direction bias: DMI (+DI / -DI / ADX) on the daily chart
    Entry timing  : Stochastic Full on the daily chart — trades on CrossOver(percD, percDSlow)

    Configure the pairlist to a single pair (e.g. BTC/USDT) before use.
    """

    INTERFACE_VERSION = 3

    can_short: bool = True

    minimal_roi = {"0": 0.10}

    stoploss = -0.05

    trailing_stop = False

    # Main (signal) timeframe
    timeframe = "1d"

    process_only_new_candles = True

    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False

    # Weekly KAMA(30) needs ~210 daily candles; round up for safety
    startup_candle_count: int = 250

    # --- Hyperoptable parameters ---

    # Weekly KAMA
    kama_period = IntParameter(5, 30, default=10, space="buy", optimize=True, load=True)

    # Daily DMI
    dmi_period = IntParameter(10, 25, default=14, space="buy", optimize=True, load=True)
    adx_threshold = DecimalParameter(
        15.0, 35.0, default=25.0, decimals=1, space="buy", optimize=True, load=True
    )

    # Daily Stochastic Full
    # STOCH(fastk_period, slowk_period, slowd_period) produces:
    #   slowk = smoothed %K,  slowd = %D = SMA(slowk)
    # percDSlow is a second SMA applied to percD
    stoch_fastk_period = IntParameter(5, 21, default=14, space="buy", optimize=True, load=True)
    stoch_slowk_period = IntParameter(1, 5, default=3, space="buy", optimize=True, load=True)
    stoch_slowd_period = IntParameter(1, 5, default=3, space="buy", optimize=True, load=True)
    stoch_slowd_slow_period = IntParameter(2, 7, default=3, space="buy", optimize=True, load=True)

    order_types = {
        "entry": "limit",
        "exit": "limit",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }

    order_time_in_force = {"entry": "GTC", "exit": "GTC"}

    plot_config = {
        "main_plot": {
            "kama_weekly_1w": {"color": "purple"},
        },
        "subplots": {
            "DMI": {
                "adx": {"color": "gray"},
                "plus_di": {"color": "green"},
                "minus_di": {"color": "red"},
            },
            "Stochastic": {
                "perc_d": {"color": "blue"},
                "perc_d_slow": {"color": "orange"},
            },
        },
    }

    def informative_pairs(self):
        pairs = self.dp.current_whitelist()
        return [(pair, "1w") for pair in pairs]

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        pair = metadata["pair"]

        # --- Weekly KAMA (trend filter) ---
        weekly_df = self.dp.get_pair_dataframe(pair=pair, timeframe="1w")
        weekly_df["kama_weekly"] = ta.KAMA(weekly_df, timeperiod=self.kama_period.value)
        # Keep only the columns we need before merging to avoid cluttering the daily frame
        weekly_slim = weekly_df[["date", "kama_weekly"]].copy()
        dataframe = merge_informative_pair(
            dataframe, weekly_slim, self.timeframe, "1w", ffill=True
        )
        # Merged column name: kama_weekly_1w

        # --- Daily DMI ---
        dataframe["adx"] = ta.ADX(dataframe, timeperiod=self.dmi_period.value)
        dataframe["plus_di"] = ta.PLUS_DI(dataframe, timeperiod=self.dmi_period.value)
        dataframe["minus_di"] = ta.MINUS_DI(dataframe, timeperiod=self.dmi_period.value)

        # --- Daily Stochastic Full ---
        # slowk = smoothed %K  |  slowd = %D = SMA(slowk, slowd_period)
        stoch = ta.STOCH(
            dataframe,
            fastk_period=self.stoch_fastk_period.value,
            slowk_period=self.stoch_slowk_period.value,
            slowk_matype=0,
            slowd_period=self.stoch_slowd_period.value,
            slowd_matype=0,
        )
        dataframe["perc_k"] = stoch["slowk"]
        dataframe["perc_d"] = stoch["slowd"]
        # Second-order smoothing: percDSlow = SMA(percD, slowd_slow_period)
        dataframe["perc_d_slow"] = (
            dataframe["perc_d"].rolling(self.stoch_slowd_slow_period.value).mean()
        )

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # Long: percD crosses above percDSlow, +DI dominates, ADX confirms trend,
        #       daily close is above weekly KAMA
        dataframe.loc[
            (
                qtpylib.crossed_above(dataframe["perc_d"], dataframe["perc_d_slow"])
                & (dataframe["plus_di"] > dataframe["minus_di"])
                & (dataframe["adx"] > self.adx_threshold.value)
                & (dataframe["close"] > dataframe["kama_weekly_1w"])
                & (dataframe["volume"] > 0)
            ),
            "enter_long",
        ] = 1

        # Short: percD crosses below percDSlow, -DI dominates, ADX confirms trend,
        #        daily close is below weekly KAMA
        dataframe.loc[
            (
                qtpylib.crossed_below(dataframe["perc_d"], dataframe["perc_d_slow"])
                & (dataframe["minus_di"] > dataframe["plus_di"])
                & (dataframe["adx"] > self.adx_threshold.value)
                & (dataframe["close"] < dataframe["kama_weekly_1w"])
                & (dataframe["volume"] > 0)
            ),
            "enter_short",
        ] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # Exit long when percD crosses back below percDSlow
        dataframe.loc[
            (
                qtpylib.crossed_below(dataframe["perc_d"], dataframe["perc_d_slow"])
                & (dataframe["volume"] > 0)
            ),
            "exit_long",
        ] = 1

        # Exit short when percD crosses back above percDSlow
        dataframe.loc[
            (
                qtpylib.crossed_above(dataframe["perc_d"], dataframe["perc_d_slow"])
                & (dataframe["volume"] > 0)
            ),
            "exit_short",
        ] = 1

        return dataframe
