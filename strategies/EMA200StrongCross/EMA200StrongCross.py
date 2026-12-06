# pragma pylint: disable=missing-docstring, invalid-name, pointless-string-statement
"""
EMA 200 Strong Cross strategy.

Ported from the TradingView Pine Script "EMA 200 Strong Cross Alert".

Entry logic (per closed 1h candle):
    - Candle opened below the 200 EMA
    - Candle closed above the 200 EMA
    - Close distance above EMA is at least `ratio_needed` x the open distance below EMA
    - Close distance above EMA is at least `min_close_pct` percent of the close price

Exit logic:
    - Exit after exactly one hour (one 1h candle) regardless of profit/loss.
"""

from datetime import datetime
from typing import Optional

import talib.abstract as ta
from pandas import DataFrame

from freqtrade.strategy import IStrategy
from freqtrade.persistence import Trade


class EMA200StrongCross(IStrategy):

    INTERFACE_VERSION = 3

    # Run on the 1 hour timeframe.
    timeframe = "1h"

    # We exit purely on time (after one hour), so disable ROI/stoploss based exits.
    # minimal_roi is set to a value that effectively never triggers on its own.
    minimal_roi = {"0": 100}

    # A wide stoploss; the time-based custom_exit is the real exit mechanism.
    stoploss = -0.99

    # Only act on fully closed candles (equivalent to barstate.isconfirmed in Pine).
    process_only_new_candles = True

    use_custom_stoploss = False

    # Only one entry signal per candle is needed.
    use_exit_signal = False
    exit_profit_only = False

    startup_candle_count: int = 200

    # --- Strategy parameters (mirror the Pine Script inputs) ---
    ema_length = 200
    ratio_needed = 2.0      # Close Distance / Open Distance Ratio
    min_close_pct = 1.0     # Min Close Distance % From Close Price

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # EMA 200
        dataframe["ema200"] = ta.EMA(dataframe, timeperiod=self.ema_length)

        # Distances (match Pine Script definitions)
        dataframe["open_distance"] = dataframe["ema200"] - dataframe["open"]
        dataframe["close_distance"] = dataframe["close"] - dataframe["ema200"]
        dataframe["close_distance_pct"] = (
            dataframe["close_distance"] / dataframe["close"]
        ) * 100

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        opened_below_ema = dataframe["open"] < dataframe["ema200"]
        closed_above_ema = dataframe["close"] > dataframe["ema200"]
        distance_ratio_ok = (
            dataframe["close_distance"] >= dataframe["open_distance"] * self.ratio_needed
        )
        min_percent_ok = dataframe["close_distance_pct"] >= self.min_close_pct

        dataframe.loc[
            (
                opened_below_ema
                & closed_above_ema
                & distance_ratio_ok
                & min_percent_ok
                & (dataframe["volume"] > 0)
            ),
            "enter_long",
        ] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # Exit is handled entirely by custom_exit (time based).
        return dataframe

    def custom_exit(
        self,
        pair: str,
        trade: Trade,
        current_time: datetime,
        current_rate: float,
        current_profit: float,
        **kwargs,
    ) -> Optional[str]:
        # Exit after one hour (one 1h candle) regardless of profit.
        hold_seconds = (current_time - trade.open_date_utc).total_seconds()
        if hold_seconds >= 3600:
            return "one_hour_elapsed"
        return None
