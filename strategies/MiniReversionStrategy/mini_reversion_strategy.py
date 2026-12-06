# pragma pylint: disable=missing-docstring, invalid-name, pointless-string-statement
"""
MiniReversionStrategy - a STARTING POINT FOR BACKTESTING, not a proven strategy.

What it does: on every candle, looks for short-term "mini deflections" -
price dipping to/through the lower Bollinger Band while RSI confirms it's
genuinely oversold (not just noise) - and enters long, expecting a reversion
back toward the middle band. Exits on RSI recovery, a move back to the
middle band, or the ROI/stoploss table below - whichever comes first.

WHY THIS IS THE RECOMMENDED STARTING POINT, RATHER THAN AN LLM DECIDING
TRADES FROM DAY ONE:
Short-horizon mean-reversion is one of the most heavily competed-over
corners of the market - it's close to the exact signal high-frequency
trading firms specialize in. Most retail attempts at it look profitable in
a naive backtest and then lose to fees and slippage once realistic costs
are modeled. Before this - or any strategy - is trusted with real money:

  1. Backtest over a LONG historical window (many months of data), with
     realistic fees and slippage configured. See docs/backtesting.md.
  2. Validate out-of-sample - don't tune parameters on the same stretch of
     data you judge performance on. That's overfitting, and it's the #1
     reason backtests look great and live trading doesn't.
  3. Run it in dry_run (paper trading) against live data for weeks, not
     days, and compare that performance to the backtest.

Only once those three agree is it worth discussing real capital - and even
then, start with an amount you are fully prepared to lose. An LLM-driven
layer (deciding position size, picking pairs, adjusting risk) is a
reasonable thing to add LATER, on top of a base strategy that has already
cleared this bar - not as the first thing that touches an exchange.
"""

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
    IntParameter,
)

# --------------------------------
import talib.abstract as ta
from technical import qtpylib


class MiniReversionStrategy(IStrategy):
    """
    Starting-point mean-reversion strategy. Read the module docstring above
    before trusting this with anything beyond backtesting/dry-run.
    """

    INTERFACE_VERSION = 3

    can_short: bool = False

    # Deliberately conservative starting ROI/stoploss table. Widen or
    # tighten these only after backtesting shows what this strategy's real
    # trade duration and volatility actually look like - don't hand-guess.
    minimal_roi = {
        "60": 0.01,   # after 60 min, take profit at +1%
        "30": 0.015,  # after 30 min, +1.5%
        "0": 0.02,    # otherwise, +2%
    }
    stoploss = -0.03  # hard 3% stop - a starting point, not a tuned value

    trailing_stop = False

    # 15m rather than something shorter: short enough to react to "mini"
    # moves, but not so short that ordinary REST-API polling latency and
    # per-trade fees dominate the signal. Change this deliberately, with a
    # backtest comparing timeframes - not as a casual default.
    timeframe = "15m"

    process_only_new_candles = True
    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False

    startup_candle_count: int = 50

    # Hyperoptable - tune these with `freqtrade hyperopt`, not by hand.
    buy_rsi = IntParameter(low=10, high=40, default=30, space="buy", optimize=True, load=True)
    sell_rsi = IntParameter(low=55, high=85, default=65, space="sell", optimize=True, load=True)

    order_types = {
        "entry": "limit",
        "exit": "limit",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }
    order_time_in_force = {"entry": "GTC", "exit": "GTC"}

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["rsi"] = ta.RSI(dataframe)

        bollinger = qtpylib.bollinger_bands(
            qtpylib.typical_price(dataframe), window=20, stds=2
        )
        dataframe["bb_lowerband"] = bollinger["lower"]
        dataframe["bb_middleband"] = bollinger["mid"]
        dataframe["bb_upperband"] = bollinger["upper"]

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (
                # "Mini deflection": price has dipped to/through the lower band
                (dataframe["close"] <= dataframe["bb_lowerband"])
                # ...while RSI confirms it's actually oversold, not just noise
                & (dataframe["rsi"] < self.buy_rsi.value)
                & (dataframe["volume"] > 0)
            ),
            "enter_long",
        ] = 1
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (
                # Reversion target reached, or RSI says the dip is over
                (
                    (dataframe["close"] >= dataframe["bb_middleband"])
                    | (dataframe["rsi"] > self.sell_rsi.value)
                )
                & (dataframe["volume"] > 0)
            ),
            "exit_long",
        ] = 1
        return dataframe
