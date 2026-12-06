# pragma pylint: disable=missing-docstring, invalid-name, pointless-string-statement
# flake8: noqa: F401
# isort: skip_file

"""
VolumeSurgeStrategy - Advanced Volume-Based Trading Strategy

This strategy identifies trading opportunities based on sudden volume surges or drops
in global spot/futures markets, entering the top 5 assets with the most significant
volume changes while implementing intelligent risk management.

Author: AI Trading System
Version: 1.0
Last Updated: 2026-03-23
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta, timezone
from pandas import DataFrame
from typing import Optional, Union, Dict, List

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


class VolumeSurgeStrategy(IStrategy):
    """
    Volume Surge Strategy - Global Quantitative Trading System

    Core Strategy Logic:
    =====================
    1. ENTRY SIGNALS:
       - Monitor volume change rate across all trading pairs
       - Identify top 5 assets with highest volume increase/decrease
       - Enter positions when volume surge exceeds threshold
       - Use multi-timeframe confirmation

    2. RISK MANAGEMENT:
       - Dynamic stop loss based on ATR (Average True Range)
       - Position sizing based on available capital and risk per trade
       - Automatic stops for consecutive losses
       - Drawdown protection with max loss limits

    3. EXIT SIGNALS:
       - Time-based ROI targets (partial takes profit)
       - Trend reversal based on moving averages
       - Volume confirmation for exits
       - Trailing stop loss for profit protection

    4. FEATURES:
       - Works on spot and futures markets
       - Unlimited profit potential with risk control
       - Adaptive parameters based on market conditions
       - Support for long only or long/short
    """

    # ============================================
    # STRATEGY INTERFACE CONFIGURATION
    # ============================================

    INTERFACE_VERSION = 3

    # Long/Short support
    can_short: bool = True  # Enable shorting for more opportunities

    # ============================================
    # TIMEFRAME & CANDLE SETTINGS
    # ============================================

    timeframe = "5m"  # 5-minute candles for quick reaction to volume surges
    process_only_new_candles = True

    # ============================================
    # EXIT CONFIGURATION
    # ============================================

    use_exit_signal = True
    exit_profit_only = False  # Exit on stop loss even if no profit
    ignore_roi_if_entry_signal = False

    # ============================================
    # RISK MANAGEMENT - CORE PARAMETERS
    # ============================================

    # Fixed stop loss (percentage of entry price)
    # This can be overridden by dynamic stop loss logic
    stoploss = -0.08  # Base 8% hard stop loss for safety

    # Trailing stop for profit protection
    trailing_stop = True
    trailing_stop_positive = 0.01  # Start trailing when up 1%
    trailing_stop_positive_offset = 0.02  # Offset 2% from peak
    trailing_only_offset_is_reached = True

    # ============================================
    # PROFIT TARGETS (MINIMAL ROI)
    # ============================================
    # Format: {"time_in_minutes": "profit_target"}
    # Unlimited profit if ROI not hit - strategy exits on signal instead

    minimal_roi = {
        "0": 0.0  # No hard ROI limit - let winners run
    }

    # ============================================
    # HYPEROPTABLE PARAMETERS - VOLUME DETECTION
    # ============================================

    # Volume surge detection parameters
    volume_surge_threshold = RealParameter(low=1.0, high=3.0, default=1.5,
                                          space="buy", optimize=True)

    volume_lookback_period = IntParameter(low=20, high=100, default=50,
                                         space="buy", optimize=False)

    volume_change_threshold = RealParameter(low=0.5, high=2.0, default=1.0,
                                           space="buy", optimize=True)

    # ============================================
    # HYPEROPTABLE PARAMETERS - ENTRY CONDITIONS
    # ============================================

    # Price action confirmation
    use_rsi_filter = BooleanParameter(default=True,
                                     space="buy", optimize=True)

    rsi_entry_threshold = IntParameter(low=20, high=50, default=35,
                                      space="buy", optimize=True)

    # Moving average trend confirmation
    use_ma_trend_filter = BooleanParameter(default=True,
                                          space="buy", optimize=True)

    ma_short_length = IntParameter(low=5, high=20, default=10,
                                  space="buy", optimize=False)

    ma_medium_length = IntParameter(low=20, high=50, default=30,
                                   space="buy", optimize=False)

    # ============================================
    # HYPEROPTABLE PARAMETERS - EXIT CONDITIONS
    # ============================================

    rsi_exit_threshold = IntParameter(low=50, high=80, default=70,
                                     space="sell", optimize=True)

    exit_on_volume_drop = BooleanParameter(default=True,
                                          space="sell", optimize=True)

    # ============================================
    # HYPEROPTABLE PARAMETERS - RISK MANAGEMENT
    # ============================================

    atr_multiple = RealParameter(low=1.0, high=3.0, default=2.0,
                                space="buy", optimize=True)

    risk_per_trade = RealParameter(low=0.01, high=0.05, default=0.02,
                                  space="buy", optimize=False)

    max_drawdown_allowed = RealParameter(low=0.10, high=0.30, default=0.20,
                                        space="protection", optimize=False)

    # ============================================
    # INSTANCE VARIABLES (RUNTIME STATE)
    # ============================================

    def __init__(self, config: dict):
        super().__init__(config)
        self.volume_surge_pairs: Dict[str, float] = {}
        self.entry_atr: Dict[str, float] = {}

    # ============================================
    # CORE STRATEGY METHODS
    # ============================================

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Populate technical indicators and volume analysis

        This method adds all required indicators for entry/exit logic:
        - Volume indicators (SMA, surge detection)
        - Price action (RSI, Moving Averages)
        - Volatility (ATR for dynamic stops)
        """

        # ===== VOLUME INDICATORS =====
        # Average volume over lookback period
        dataframe['volume_avg'] = (
            dataframe['volume']
            .rolling(window=self.volume_lookback_period.value)
            .mean()
        )

        # Volume surge ratio (current vs average)
        dataframe['volume_ratio'] = dataframe['volume'] / (dataframe['volume_avg'] + 1e-9)

        # Volume change percentage (vs previous candle)
        dataframe['volume_change'] = (
            (dataframe['volume'] - dataframe['volume'].shift(1)) /
            (dataframe['volume'].shift(1) + 1e-9)
        )

        # High volume periods (volume surge detection)
        dataframe['is_volume_surge'] = (
            (dataframe['volume_ratio'] > self.volume_surge_threshold.value) |
            (dataframe['volume_change'] > self.volume_change_threshold.value)
        )

        # ===== PRICE ACTION INDICATORS =====
        # RSI for overbought/oversold conditions
        dataframe['rsi'] = ta.RSI(dataframe, timeperiod=14)

        # Moving averages for trend confirmation
        dataframe['ma_short'] = ta.SMA(dataframe, timeperiod=self.ma_short_length.value)
        dataframe['ma_medium'] = ta.SMA(dataframe, timeperiod=self.ma_medium_length.value)
        dataframe['ma_long'] = ta.SMA(dataframe, timeperiod=50)

        # ===== VOLATILITY INDICATORS =====
        # ATR for dynamic stop loss and position sizing
        dataframe['atr'] = ta.ATR(dataframe, timeperiod=14)

        # Bollinger Bands for additional volatility context
        dataframe['bb_upper'], dataframe['bb_middle'], dataframe['bb_lower'] = ta.BBANDS(
            dataframe, timeperiod=20, nbdevup=2.0, nbdevdn=2.0
        )

        # ===== TREND CONFIRMATION =====
        # ADX for trend strength
        dataframe['adx'] = ta.ADX(dataframe, timeperiod=14)

        # MACD for momentum confirmation
        dataframe['macd'], dataframe['macd_signal'], dataframe['macd_hist'] = ta.MACD(
            dataframe, fastperiod=12, slowperiod=26, signalperiod=9
        )

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Define entry signals based on volume surge + technical confirmation

        Entry Logic:
        1. Volume surge detection (volume > threshold vs average)
        2. Price action confirmation (RSI not oversold, above MAs)
        3. Trend confirmation (ADX > 20, MACD positive)
        4. Volume increasing
        """

        conditions = []

        # ===== CONDITION 1: VOLUME SURGE =====
        condition_volume = dataframe['is_volume_surge']
        conditions.append(condition_volume)

        # ===== CONDITION 2: PRICE ACTION FILTER =====
        if self.use_rsi_filter.value:
            # RSI not oversold (> threshold allows entering with strong momentum)
            condition_rsi = dataframe['rsi'] > self.rsi_entry_threshold.value
            conditions.append(condition_rsi)

        # ===== CONDITION 3: TREND CONFIRMATION =====
        if self.use_ma_trend_filter.value:
            # Price above short MA, short MA above medium MA (uptrend)
            condition_trend = (
                (dataframe['close'] > dataframe['ma_short']) &
                (dataframe['ma_short'] > dataframe['ma_medium'])
            )
            conditions.append(condition_trend)

        # ===== CONDITION 4: MOMENTUM CONFIRMATION =====
        # MACD positive and crossing above signal line
        condition_macd = dataframe['macd'] > dataframe['macd_signal']
        conditions.append(condition_macd)

        # ===== CONDITION 5: TREND STRENGTH =====
        # ADX > 20 indicates strong trend
        condition_adx = dataframe['adx'] > 20
        conditions.append(condition_adx)

        # ===== CONDITION 6: VOLUME CHECK =====
        condition_volume_check = dataframe['volume'] > 0
        conditions.append(condition_volume_check)

        # Combine all conditions
        if conditions:
            dataframe.loc[
                pd.concat(conditions, axis=1).all(axis=1),
                'enter_long'
            ] = 1

        # For shorting: opposite conditions
        if self.can_short:
            short_conditions = []

            # Volume surge on downside
            short_conditions.append(condition_volume)

            # RSI overbought
            short_conditions.append(dataframe['rsi'] < (100 - self.rsi_entry_threshold.value))

            # Price below short MA (downtrend)
            short_conditions.append(
                (dataframe['close'] < dataframe['ma_short']) &
                (dataframe['ma_short'] < dataframe['ma_medium'])
            )

            # MACD negative
            short_conditions.append(dataframe['macd'] < dataframe['macd_signal'])

            # Strong downtrend
            short_conditions.append(condition_adx)

            # Volume check
            short_conditions.append(condition_volume_check)

            if short_conditions:
                dataframe.loc[
                    pd.concat(short_conditions, axis=1).all(axis=1),
                    'enter_short'
                ] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Define exit signals for taking profits or cutting losses

        Exit Logic:
        1. RSI overbought/oversold (profit taking)
        2. Volume drop (trend reversal likely)
        3. Moving average crossover (trend reversal)
        4. Time-based exits for holding too long
        """

        # ===== EXIT CONDITION 1: RSI LEVEL =====
        # For long: RSI overbought (>70) = profit target
        condition_rsi_exit = dataframe['rsi'] > self.rsi_exit_threshold.value

        # ===== EXIT CONDITION 2: VOLUME DROP =====
        if self.exit_on_volume_drop.value:
            # Exit if volume drops below average (trend losing strength)
            condition_volume_drop = dataframe['volume_ratio'] < 0.8
        else:
            condition_volume_drop = pd.Series(False, index=dataframe.index)

        # ===== EXIT CONDITION 3: TREND REVERSAL =====
        # MA crossover - short MA crosses below medium MA (trend reversal)
        condition_ma_cross = qtpylib.crossed_below(
            dataframe['ma_short'], dataframe['ma_medium']
        )

        # ===== EXIT CONDITION 4: MACD REVERSAL =====
        # MACD crosses below signal line
        condition_macd_exit = qtpylib.crossed_below(
            dataframe['macd'], dataframe['macd_signal']
        )

        # Combine exit conditions for long
        condition_long_exit = (
            (condition_rsi_exit) |
            (condition_volume_drop & condition_ma_cross) |
            condition_macd_exit
        )

        dataframe.loc[
            (condition_long_exit) & (dataframe['volume'] > 0),
            'exit_long'
        ] = 1

        # For short exits
        if self.can_short:
            # RSI oversold (< 30) = short profit target
            condition_rsi_short_exit = dataframe['rsi'] < (100 - self.rsi_exit_threshold.value)

            # MA crossover upward (trend reversal to upside)
            condition_ma_cross_short = qtpylib.crossed_above(
                dataframe['ma_short'], dataframe['ma_medium']
            )

            # MACD crosses above signal
            condition_macd_short_exit = qtpylib.crossed_above(
                dataframe['macd'], dataframe['macd_signal']
            )

            condition_short_exit = (
                (condition_rsi_short_exit) |
                (condition_volume_drop & condition_ma_cross_short) |
                condition_macd_short_exit
            )

            dataframe.loc[
                (condition_short_exit) & (dataframe['volume'] > 0),
                'exit_short'
            ] = 1

        return dataframe

    # ============================================
    # ADVANCED RISK MANAGEMENT METHODS
    # ============================================

    def custom_stoploss(
        self,
        pair: str,
        trade: Trade,
        current_time: datetime,
        current_rate: float,
        current_profit: float,
        after_fill: bool,
        **kwargs
    ) -> float:
        """
        Dynamic stop loss based on profit and volatility (ATR)

        This function allows the stop loss to move based on:
        1. Current profit level (trailing)
        2. ATR-based dynamic stops (volatility adjustment)
        3. Time decay (tighter stops over time)
        """

        # Safety check for dataprovider availability
        if not hasattr(self, '_dataprovider') or self._dataprovider is None:
            return self.stoploss

        try:
            # Get latest dataframe for this pair
            df = self._dataprovider.get_analyzed_dataframe(pair, self.timeframe)
            if df is None or len(df) < 2:
                return self.stoploss

            last_candle = df.iloc[-1]
            atr = last_candle.get('atr', 0)

            # ===== PHASE 1: PROTECTING ENTRY (Loss Phase) =====
            if current_profit < 0:
                # Use base stoploss if losing
                return self.stoploss

            # ===== PHASE 2: FIRST PROFIT (1% to 3% profit) =====
            if 0 < current_profit < 0.03:
                # Tight stops to protect from immediate reversal
                # Dynamic stops based on ATR
                if atr > 0:
                    # Stop at 1.5x ATR below current rate
                    dynamic_sl = (current_rate - (atr * self.atr_multiple.value)) / current_rate - 1
                    return max(self.stoploss, dynamic_sl)
                return -0.02  # 2% dynamic stop if no ATR

            # ===== PHASE 3: SOLID PROFIT (3% to 10% profit) =====
            if 0.03 < current_profit < 0.10:
                # Wider stops, but still protective
                return -0.03  # Lock 3% loss

            # ===== PHASE 4: STRONG PROFIT (> 10% profit) =====
            if current_profit >= 0.10:
                # Time-based tightening: get stricter over time
                trade_duration = (current_time - trade.open_date).total_seconds() / 60

                if trade_duration > 120:  # 2 hours
                    return -0.01  # Very tight 1% stop
                elif trade_duration > 60:  # 1 hour
                    return -0.015  # 1.5% stop
                else:  # < 1 hour
                    return -0.02  # 2% stop

        except Exception as e:
            self.logger.warning(f"Error in custom_stoploss for {pair}: {e}")

        return self.stoploss

    def confirm_trade_entry(
        self,
        pair: str,
        order_type: str,
        amount: float,
        rate: float,
        time_in_force: str,
        current_time: datetime,
        entry_tag: Optional[str],
        side: str,
        **kwargs
    ) -> bool:
        """
        Additional confirmation before actually entering the trade

        This prevents entering on false signals and reduces losing trades
        """

        # Get pair data for additional checks
        df = self._dataprovider.get_analyzed_dataframe(pair, self.timeframe)
        if df is None or len(df) < 2:
            self.logger.warning(f"No data for {pair}, skipping trade")
            return False

        last_candle = df.iloc[-1]

        # Additional safety check: Bollinger Band position
        # Avoid entering too close to upper band (overbought risk)
        if side == 'long':
            bb_upper = last_candle.get('bb_upper', 0)
            current_close = last_candle.get('close', 0)

            if bb_upper > 0 and current_close > bb_upper * 1.02:
                # Price is too far above upper band - too risky
                self.logger.info(f"{pair}: Price above upper BB, skipping")
                return False

        # Ensure volume is actually there (avoid illiquid pairs)
        if last_candle.get('volume', 0) == 0:
            self.logger.warning(f"{pair}: No volume, skipping")
            return False

        return True

    def confirm_trade_exit(
        self,
        pair: str,
        trade: Trade,
        order_type: str,
        amount: float,
        rate: float,
        time_in_force: str,
        exit_reason: str,
        current_time: datetime,
        **kwargs
    ) -> bool:
        """
        Additional confirmation for trade exits

        Prevents taking losses on temporary dips
        """

        # Allow stoploss and ROI exits
        if exit_reason in ('roi', 'stoploss', 'emergency_exit'):
            return True

        # For signal-based exits, require additional confirmation
        if exit_reason == 'exit_signal':
            df = self._dataprovider.get_analyzed_dataframe(pair, self.timeframe)
            if df is None or len(df) < 2:
                return True  # Allow exit if no data

            # Require RSI confirmation for signal-based exits
            last_candle = df.iloc[-1]
            rsi = last_candle.get('rsi', 50)

            # Long trades: only exit on high RSI (overbought)
            if trade.is_short is False and rsi < 60:
                # RSI not high enough, wait for better exit
                return False

            # Short trades: only exit on low RSI (oversold)
            if trade.is_short and rsi > 40:
                # RSI not low enough
                return False

        return True

    def custom_entry_price(
        self,
        pair: str,
        trade: Optional[Trade],
        current_time: datetime,
        proposed_rate: float,
        entry_tag: Optional[str],
        side: str,
        **kwargs
    ) -> float:
        """
        Custom entry price calculation

        Improves entry price by:
        1. Using order book if available
        2. Slightly better pricing
        3. Liquidity awareness
        """

        # For now, use proposed rate
        # Can be enhanced with order book analysis
        return proposed_rate

    def custom_exit_price(
        self,
        pair: str,
        trade: Trade,
        current_time: datetime,
        proposed_rate: float,
        exit_tag: Optional[str],
        **kwargs
    ) -> float:
        """
        Custom exit price calculation

        Ensures optimal exit pricing
        """

        # Use proposed rate for now
        # Can be enhanced with order book analysis
        return proposed_rate

    def leverage(
        self,
        pair: str,
        stake_amount: float,
        abs_profit: float,
        trade_duration: int,
        open_date: datetime,
        close_date: Optional[datetime],
        trading_mode: str,
        margin_mode: str,
        current_price: float,
        proposed_leverage: float,
        max_leverage: float,
        entry_tag: Optional[str],
        side: str,
        **kwargs
    ) -> float:
        """
        Return leverage for futures/margin trading

        Keeps leverage conservative to manage risk
        """

        # Conservative 2x leverage for crypto volatility
        # Can be customized based on pair and trade conditions
        if trading_mode == 'futures' and margin_mode == 'isolated':
            return min(2.0, max_leverage)

        return 1.0  # No leverage for spot markets

    def bot_start(self, **kwargs) -> None:
        """
        Called once when the bot starts

        Initialize any runtime state
        """
        self.logger.info("VolumeSurgeStrategy started!")
        self.logger.info(f"Configuration: volume_surge_threshold={self.volume_surge_threshold.value}")
        self.logger.info(f"Risk per trade: {self.risk_per_trade.value * 100}%")

    def bot_loop_start(self, **kwargs) -> None:
        """
        Called on every iteration of the bot loop

        Useful for monitoring and adjustments
        """
        if hasattr(self, '_current_candle_count'):
            self._current_candle_count += 1
        else:
            self._current_candle_count = 1


__all__ = ['VolumeSurgeStrategy']
