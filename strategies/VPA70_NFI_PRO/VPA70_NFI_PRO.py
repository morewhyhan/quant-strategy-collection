# pragma pylint: disable=missing-module-docstring, invalid-name
"""
VPA70_NFI_PRO
---------------
A compact Freqtrade v3 strategy inspired by the multi-timeframe/trend-filter
ideas used by NostalgiaForInfinity, but written independently for testing.

IMPORTANT:
- This is NOT the original NFI code.
- It does NOT guarantee a 70% win rate.
- Designed for ETH/USDT 5m testing, with 15m + 1h + 4h confirmation.
- For Futures, enable futures in config and test in dry-run first.
"""

from datetime import datetime
from typing import Optional

import numpy as np
import pandas as pd
import talib.abstract as ta
from pandas import DataFrame

from freqtrade.persistence import Trade
from freqtrade.strategy import IStrategy, merge_informative_pair, stoploss_from_absolute


class VPA70_NFI_PRO(IStrategy):
    INTERFACE_VERSION = 3

    # Main timeframe
    timeframe = "5m"

    # Higher-timeframe filters
    informative_timeframes = ("15m", "1h", "4h")

    # Futures support. Set trading_mode=futures in config when testing Futures.
    can_short = True

    # Conservative starting risk. Do not increase leverage just to improve
    # backtest results.
    stoploss = -0.02

    # ROI is intentionally modest; exits are also signal based.
    minimal_roi = {
        "0": 0.018,
        "60": 0.012,
        "180": 0.008,
        "360": 0.0,
    }

    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False

    process_only_new_candles = True
    startup_candle_count = 250

    # No forced trailing stop at this stage.
    trailing_stop = False

    def informative_pairs(self):
        pairs = self.dp.current_whitelist()
        return [(pair, tf) for pair in pairs for tf in self.informative_timeframes]

    @staticmethod
    def _add_htf_indicators(dataframe: DataFrame) -> DataFrame:
        dataframe["ema20"] = ta.EMA(dataframe, timeperiod=20)
        dataframe["ema50"] = ta.EMA(dataframe, timeperiod=50)
        dataframe["ema200"] = ta.EMA(dataframe, timeperiod=200)
        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)
        dataframe["adx"] = ta.ADX(dataframe, timeperiod=14)
        dataframe["atr"] = ta.ATR(dataframe, timeperiod=14)
        return dataframe

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # Main 5m indicators
        dataframe["ema9"] = ta.EMA(dataframe, timeperiod=9)
        dataframe["ema20"] = ta.EMA(dataframe, timeperiod=20)
        dataframe["ema50"] = ta.EMA(dataframe, timeperiod=50)
        dataframe["ema200"] = ta.EMA(dataframe, timeperiod=200)

        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)
        dataframe["adx"] = ta.ADX(dataframe, timeperiod=14)
        dataframe["atr"] = ta.ATR(dataframe, timeperiod=14)

        # VPA-style volume features
        dataframe["vol_ma20"] = dataframe["volume"].rolling(20).mean()
        dataframe["vol_ratio"] = (
            dataframe["volume"] / dataframe["vol_ma20"].replace(0, np.nan)
        )

        candle_range = (dataframe["high"] - dataframe["low"]).replace(0, np.nan)
        dataframe["body"] = (dataframe["close"] - dataframe["open"]).abs()
        dataframe["body_ratio"] = dataframe["body"] / candle_range
        dataframe["close_location"] = (
            (dataframe["close"] - dataframe["low"]) / candle_range
        )

        # Money-flow style pressure: signed volume normalized by volume MA.
        dataframe["vpa_pressure"] = (
            np.sign(dataframe["close"] - dataframe["open"])
            * dataframe["vol_ratio"]
            * dataframe["body_ratio"].fillna(0)
        )

        # Rolling pressure helps avoid entering on a single random candle.
        dataframe["vpa_pressure_ma"] = dataframe["vpa_pressure"].rolling(3).mean()

        # Higher timeframes.
        for tf in self.informative_timeframes:
            informative = self.dp.get_pair_dataframe(
                pair=metadata["pair"],
                timeframe=tf,
            )
            informative = self._add_htf_indicators(informative)

            # Keep only columns needed after merge.
            informative = informative[
                [
                    "date",
                    "close",
                    "ema20",
                    "ema50",
                    "ema200",
                    "rsi",
                    "adx",
                    "atr",
                ]
            ]

            dataframe = merge_informative_pair(
                dataframe,
                informative,
                self.timeframe,
                tf,
                ffill=True,
            )

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # 1h + 4h trend agreement.
        long_htf = (
            (dataframe["ema50_1h"] > dataframe["ema200_1h"])
            & (dataframe["ema50_4h"] > dataframe["ema200_4h"])
            & (dataframe["close_1h"] > dataframe["ema50_1h"])
            & (dataframe["close_4h"] > dataframe["ema50_4h"])
        )

        short_htf = (
            (dataframe["ema50_1h"] < dataframe["ema200_1h"])
            & (dataframe["ema50_4h"] < dataframe["ema200_4h"])
            & (dataframe["close_1h"] < dataframe["ema50_1h"])
            & (dataframe["close_4h"] < dataframe["ema50_4h"])
        )

        # 15m confirmation.
        long_15m = (
            (dataframe["ema20_15m"] > dataframe["ema50_15m"])
            & (dataframe["close_15m"] > dataframe["ema20_15m"])
            & (dataframe["rsi_15m"] > 50)
            & (dataframe["adx_15m"] > 18)
        )

        short_15m = (
            (dataframe["ema20_15m"] < dataframe["ema50_15m"])
            & (dataframe["close_15m"] < dataframe["ema20_15m"])
            & (dataframe["rsi_15m"] < 50)
            & (dataframe["adx_15m"] > 18)
        )

        # Main 5m trend/momentum.
        long_5m = (
            (dataframe["ema9"] > dataframe["ema20"])
            & (dataframe["ema20"] > dataframe["ema50"])
            & (dataframe["close"] > dataframe["ema20"])
            & (dataframe["rsi"].between(52, 68))
            & (dataframe["adx"] > 20)
        )

        short_5m = (
            (dataframe["ema9"] < dataframe["ema20"])
            & (dataframe["ema20"] < dataframe["ema50"])
            & (dataframe["close"] < dataframe["ema20"])
            & (dataframe["rsi"].between(32, 48))
            & (dataframe["adx"] > 20)
        )

        # VPA confirmation:
        # volume >= 1.20x average, decent candle body, and directional pressure.
        long_vpa = (
            (dataframe["vol_ratio"] >= 1.20)
            & (dataframe["body_ratio"] >= 0.45)
            & (dataframe["close_location"] >= 0.65)
            & (dataframe["vpa_pressure_ma"] > 0.15)
        )

        short_vpa = (
            (dataframe["vol_ratio"] >= 1.20)
            & (dataframe["body_ratio"] >= 0.45)
            & (dataframe["close_location"] <= 0.35)
            & (dataframe["vpa_pressure_ma"] < -0.15)
        )

        dataframe.loc[
            long_htf
            & long_15m
            & long_5m
            & long_vpa
            & (dataframe["volume"] > 0),
            "enter_long",
        ] = 1

        dataframe.loc[
            short_htf
            & short_15m
            & short_5m
            & short_vpa
            & (dataframe["volume"] > 0),
            "enter_short",
        ] = 1

        dataframe.loc[
            long_htf & long_15m & long_5m & long_vpa,
            "enter_tag",
        ] = "VPA70_LONG"

        dataframe.loc[
            short_htf & short_15m & short_5m & short_vpa,
            "enter_tag",
        ] = "VPA70_SHORT"

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # Long exit: momentum/trend deterioration.
        dataframe.loc[
            (
                (
                    (dataframe["ema9"] < dataframe["ema20"])
                    & (dataframe["rsi"] < 48)
                )
                | (
                    (dataframe["close"] < dataframe["ema50"])
                    & (dataframe["adx"] > 20)
                )
            ),
            "exit_long",
        ] = 1

        # Short exit: momentum/trend deterioration.
        dataframe.loc[
            (
                (
                    (dataframe["ema9"] > dataframe["ema20"])
                    & (dataframe["rsi"] > 52)
                )
                | (
                    (dataframe["close"] > dataframe["ema50"])
                    & (dataframe["adx"] > 20)
                )
            ),
            "exit_short",
        ] = 1

        return dataframe

    def custom_stoploss(
        self,
        pair: str,
        trade: Trade,
        current_time: datetime,
        current_rate: float,
        current_profit: float,
        after_fill: bool,
        **kwargs,
    ) -> Optional[float]:
        """
        ATR-based stop, capped at a sensible maximum distance.
        This is intentionally conservative for the first test.
        """
        if self.dp is None:
            return self.stoploss

        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if dataframe is None or dataframe.empty:
            return self.stoploss

        last = dataframe.iloc[-1]
        atr = float(last.get("atr", np.nan))

        if not np.isfinite(atr) or atr <= 0 or current_rate <= 0:
            return self.stoploss

        # About 1.6 ATR, but never wider than 2.0% of price.
        stop_distance = min((atr * 1.6) / current_rate, 0.02)

        # Once trade is >1.0% in profit, tighten risk.
        if current_profit > 0.01:
            stop_distance = min(stop_distance, 0.008)

        stop_price = (
            current_rate * (1 - stop_distance)
            if not trade.is_short
            else current_rate * (1 + stop_distance)
        )

        return stoploss_from_absolute(
            stop_price,
            current_rate=current_rate,
            is_short=trade.is_short,
            leverage=trade.leverage,
        )
