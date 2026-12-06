"""
MiMoStrategyAI — FreqAI-powered LightGBM strategy for Freqtrade
Extends MiMoStrategy with machine learning price direction prediction.

Uses LightGBM regressor to predict future price returns based on
technical indicator features across multiple timeframes.

Author: Stark's ATS
"""

import logging
from typing import Dict, Optional

import numpy as np
import pandas as pd
import talib.abstract as ta
from pandas import DataFrame
from technical import qtpylib

from freqtrade.strategy import IStrategy, merge_informative_pair

logger = logging.getLogger(__name__)


class MiMoStrategyAI(IStrategy):
    """
    FreqAI strategy using LightGBM to predict price direction.

    The model predicts the % price change over the next N candles.
    Entry signal: model predicts price will rise > threshold.
    Exit signal: model predicts price will fall or stagnate.
    """

    INTERFACE_VERSION = 3

    can_short: bool = False

    # ── ROI ──────────────────────────────────────────────────
    minimal_roi = {
        "120": 0.005,
        "60": 0.01,
        "30": 0.02,
        "0": 0.04,
    }

    # ── Stoploss ─────────────────────────────────────────────
    stoploss = -0.08

    # ── Trailing stop ────────────────────────────────────────
    trailing_stop = True
    trailing_stop_positive = 0.01
    trailing_stop_positive_offset = 0.02
    trailing_only_offset_is_reached = True

    # ── Timeframe ────────────────────────────────────────────
    timeframe = "15m"

    # ── Startup ──────────────────────────────────────────────
    process_only_new_candles = True
    startup_candle_count: int = 200

    # ── FreqAI required settings ─────────────────────────────
    # FreqAI will populate these - we tell it our feature set
    # and it manages the ML model lifecycle

    # ── Protections ──────────────────────────────────────────
    @property
    def protections(self):
        return [
            {"method": "CooldownPeriod", "stop_duration_candles": 3},
            {
                "method": "MaxDrawdown",
                "trade_limit": 20,
                "lookback_period": 1440,
                "max_allowed_drawdown": 0.20,
            },
            {
                "method": "StoplossGuard",
                "trade_limit": 4,
                "lookback_period": 1440,
                "only_per_pair": False,
            },
        ]

    # ── Exit signals ─────────────────────────────────────────
    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False

    # ── Plot config ──────────────────────────────────────────
    plot_config = {
        "main_plot": {
            "ema_fast": {"color": "blue"},
            "ema_slow": {"color": "orange"},
        },
        "subplots": {
            "RSI": {
                "rsi": {"color": "red"},
            },
            "MACD": {
                "macd": {"color": "blue"},
                "macdsignal": {"color": "orange"},
                "macdhist": {"color": "green", "type": "bar"},
            },
            "FreqAI": {
                "&s-close_price_mean_24": {"color": "purple"},
            },
        },
    }

    # ── Order types ──────────────────────────────────────────
    order_types = {
        "entry": "limit",
        "exit": "limit",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }

    order_time_in_force = {"entry": "GTC", "exit": "GTC"}

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Calculate technical indicators used as FreqAI features.

        FreqAI will automatically:
        - Add these as features to the model
        - Add informative pair data (BTC/USDT 15m, 1h)
        - Add informative timeframe data (1h)
        - Handle train/predict splitting
        """

        # ── RSI ──────────────────────────────────────────────
        dataframe["rsi"] = ta.RSI(dataframe)

        # ── MACD ─────────────────────────────────────────────
        macd = ta.MACD(dataframe)
        dataframe["macd"] = macd["macd"]
        dataframe["macdsignal"] = macd["macdsignal"]
        dataframe["macdhist"] = macd["macdhist"]

        # ── EMAs ─────────────────────────────────────────────
        dataframe["ema_fast"] = ta.EMA(dataframe, timeperiod=9)
        dataframe["ema_slow"] = ta.EMA(dataframe, timeperiod=21)

        # ── Bollinger Bands ──────────────────────────────────
        bollinger = qtpylib.bollinger_bands(
            qtpylib.typical_price(dataframe), window=20, stds=2
        )
        dataframe["bb_lowerband"] = bollinger["lower"]
        dataframe["bb_middleband"] = bollinger["mid"]
        dataframe["bb_upperband"] = bollinger["upper"]
        dataframe["bb_percent"] = (dataframe["close"] - dataframe["bb_lowerband"]) / (
            dataframe["bb_upperband"] - dataframe["bb_lowerband"]
        )
        dataframe["bb_width"] = (
            (dataframe["bb_upperband"] - dataframe["bb_lowerband"])
            / dataframe["bb_middleband"]
        )

        # ── ADX ──────────────────────────────────────────────
        dataframe["adx"] = ta.ADX(dataframe)

        # ── Volume ───────────────────────────────────────────
        dataframe["volume_sma"] = ta.SMA(dataframe["volume"], timeperiod=20)
        dataframe["volume_ratio"] = dataframe["volume"] / dataframe["volume_sma"]

        # ── Stochastic ───────────────────────────────────────
        stoch_fast = ta.STOCHF(dataframe)
        dataframe["fastd"] = stoch_fast["fastd"]
        dataframe["fastk"] = stoch_fast["fastk"]

        # ── MFI ──────────────────────────────────────────────
        dataframe["mfi"] = ta.MFI(dataframe)

        # ── ATR ──────────────────────────────────────────────
        dataframe["atr"] = ta.ATR(dataframe)

        # ── SAR ──────────────────────────────────────────────
        dataframe["sar"] = ta.SAR(dataframe)

        # ── Candlestick patterns ─────────────────────────────
        dataframe["engulfing"] = ta.CDLENGULFING(dataframe)
        dataframe["hammer"] = ta.CDLHAMMER(dataframe)

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Entry signals using FreqAI model predictions.

        The FreqAI model predicts &s-close_price_mean_24 (mean price change
        over next 24 candles). We enter long when the prediction is positive
        and above a threshold, combined with basic technical filters.
        """
        dataframe.loc[
            (
                # FreqAI prediction: price expected to rise
                (dataframe["&s-close_price_mean_24"] > 0.005)
                &
                # Basic technical filter: not overbought
                (dataframe["rsi"] < 65)
                &
                # MACD positive or crossing up
                (
                    (dataframe["macdhist"] > 0)
                    | (qtpylib.crossed_above(dataframe["macd"], dataframe["macdsignal"]))
                )
                &
                # Volume present
                (dataframe["volume"] > 0)
            ),
            "enter_long",
        ] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Exit signals using FreqAI model predictions.

        Exit when the model predicts price decline or stagnation,
        combined with technical overbought conditions.
        """
        dataframe.loc[
            (
                # FreqAI prediction: price expected to fall
                (dataframe["&s-close_price_mean_24"] < 0)
                &
                # Technical confirmation: overbought
                (dataframe["rsi"] > 60)
                &
                # MACD bearish
                (dataframe["macdhist"] < 0)
                &
                # Volume present
                (dataframe["volume"] > 0)
            ),
            "exit_long",
        ] = 1

        return dataframe

    def custom_stake_amount(self, pair: str, current_time, current_rate: float,
                            proposed_stake: float, min_stake: Optional[float],
                            max_stake: float, leverage: float,
                            entry_tag: Optional[str], side: str, **kwargs) -> float:
        """Position sizing based on prediction confidence."""
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if len(dataframe) < 1:
            return proposed_stake

        last_candle = dataframe.iloc[-1]
        prediction = last_candle.get("&s-close_price_mean_24", 0)

        # Scale position by prediction confidence
        if prediction > 0.02:       # Very confident
            return proposed_stake * 1.2
        elif prediction > 0.01:     # Confident
            return proposed_stake
        else:                       # Less confident
            return proposed_stake * 0.7

    def confirm_trade_entry(self, pair: str, order_type: str, amount: float,
                            rate: float, time_in_force: str, current_time,
                            entry_tag: Optional[str], side: str, **kwargs) -> bool:
        """Final safety checks before trade entry."""
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if len(dataframe) < 1:
            return False

        last_candle = dataframe.iloc[-1]

        # Don't enter if RSI is extreme
        if last_candle["rsi"] > 75:
            return False

        # Don't enter if ADX too low (no trend)
        if last_candle["adx"] < 12:
            return False

        # Don't enter if prediction is negative
        if last_candle.get("&s-close_price_mean_24", 0) < 0:
            return False

        return True
