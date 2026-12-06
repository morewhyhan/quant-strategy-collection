"""
MiMoStrategy — AI-enhanced trading strategy for Freqtrade
Combines technical analysis (RSI, MACD, EMA, BB, Volume) with AI sentiment.

This strategy uses:
1. Technical indicators as primary signals
2. Volume confirmation
3. Multi-timeframe trend alignment
4. Guard pipeline inspired by OpenAlice's UTA guards

Author: Stark's ATS
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta, timezone
from pandas import DataFrame
from typing import Optional, Union

from freqtrade.strategy import (
    IStrategy,
    Trade,
    Order,
    informative,
    BooleanParameter,
    CategoricalParameter,
    DecimalParameter,
    IntParameter,
    RealParameter,
    merge_informative_pair,
    stoploss_from_open,
)

import talib.abstract as ta
from technical import qtpylib


class MiMoStrategy(IStrategy):
    """
    AI-Enhanced Strategy combining multiple technical indicators
    with volume analysis and trend alignment.

    Entry Logic:
    - RSI oversold + MACD bullish crossover + price above EMA support
    - Volume spike confirmation
    - Bollinger Band squeeze breakout

    Exit Logic:
    - RSI overbought + MACD bearish crossover
    - Trailing stop with profit protection
    - Time-based exit (minimal ROI)

    Guards (OpenAlice-inspired):
    - Max position size enforcement
    - Cooldown between trades per pair
    - Daily loss limit
    """

    INTERFACE_VERSION = 3

    can_short: bool = False

    # ── ROI (take profit) ──────────────────────────────────
    # v2 (2026-06-04): tightened to catch profits faster in choppy market.
    # 0:3% / 30:2% / 60:1% replaces the old 0:4% / 30:2% / 60:1% / 120:0.5%
    # (the 120m tail was eating into profitability during mean-reverting regimes)
    minimal_roi = {
        "120": 0.01,    # 1% after 2 hours
        "60": 0.02,     # 2% after 1 hour
        "30": 0.035,    # 3.5% after 30 min
        "0": 0.05,      # 5% immediate — let winners run
    }

    # ── Stoploss ───────────────────────────────────────────
    # v2 (2026-06-04): tightened from -0.08 → -0.04 to cut losers in half.
    # Baseline avg loss was -8.34%; new ceiling is -4% which aligns with
    # the 2:1 R:R target when paired with avg win +1.5%.
    stoploss = -0.04  # 4% max loss (was 8%)

    # ── Trailing stop ──────────────────────────────────────
    trailing_stop = True
    trailing_stop_positive = 0.015      # Trail 1.5% below peak (was 1%)
    trailing_stop_positive_offset = 0.02 # Start trailing after 2% profit
    trailing_only_offset_is_reached = True

    # ── Custom stoploss ──────────────────────────────────
    # Disabled: built-in trailing + hard stoploss handle exits better.
    # The profit-lock from custom_stoploss was conflicting with trailing
    # on 15m timeframe, causing -7%+ losses through trailing_stop_loss.
    use_custom_stoploss = False

    # ── Timeframe ──────────────────────────────────────────
    timeframe = "15m"

    # ── Startup ────────────────────────────────────────────
    process_only_new_candles = True
    startup_candle_count: int = 200

    # ── Protections (tightened 2026-06-04 after -8.89% bleed) ──
    @property
    def protections(self):
        return [
            {"method": "CooldownPeriod", "stop_duration_candles": 6},  # 90 min pause after a trade
            {"method": "MaxDrawdown", "trade_limit": 20, "lookback_period": 1440, "max_allowed_drawdown": 0.05},  # 5% DD = block entries (was 10%)
            {"method": "StoplossGuard", "trade_limit": 3, "lookback_period": 720, "only_per_pair": False},  # 3 SL in 12h = pause
        ]

    # ── Exit signals ───────────────────────────────────────
    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False

    # ── Hyperopt Parameters ────────────────────────────────
    # Buy params (relaxed for more signals)
    buy_rsi = IntParameter(30, 70, default=55, space="buy", optimize=True, load=True)
    buy_ema_fast = IntParameter(5, 20, default=9, space="buy", optimize=True, load=True)
    buy_ema_slow = IntParameter(20, 50, default=21, space="buy", optimize=True, load=True)
    buy_volume_factor = DecimalParameter(0.3, 2.0, default=0.5, space="buy", optimize=True, load=True)

    # Sell params
    sell_rsi = IntParameter(55, 85, default=65, space="sell", optimize=True, load=True)
    sell_macd_threshold = DecimalParameter(-0.5, 0.5, default=0.0, space="sell", optimize=True, load=True)

    # Short params
    short_rsi = IntParameter(60, 85, default=70, space="sell", optimize=True, load=True)
    exit_short_rsi = IntParameter(20, 40, default=30, space="exit", optimize=True, load=True)

    # ── Correlation Categories ─────────────────────────────
    PAIR_CATEGORIES = {
        "L1": {"BTC/USDT", "ETH/USDT", "SOL/USDT", "BNB/USDT", "ADA/USDT", "AVAX/USDT", "DOT/USDT", "NEAR/USDT", "APT/USDT", "SUI/USDT"},
        "L2": {"ARB/USDT", "OP/USDT", "TIA/USDT", "SEI/USDT"},
        "Meme": {"PEPE/USDT", "WIF/USDT", "BONK/USDT", "FLOKI/USDT", "SHIB/USDT", "DOGE/USDT"},
        "DeFi": {"AAVE/USDT", "MKR/USDT", "CRV/USDT", "LDO/USDT", "UNI/USDT", "DYDX/USDT", "GMX/USDT", "COMP/USDT", "SNX/USDT", "SUSHI/USDT"},
        "AI": {"FET/USDT", "RENDER/USDT", "INJ/USDT"},
        "Gaming": {"GALA/USDT", "SAND/USDT", "MANA/USDT", "AXS/USDT", "ILV/USDT", "ALICE/USDT", "ENJ/USDT"},
        "Payment": {"XRP/USDT", "LTC/USDT", "XLM/USDT", "ALGO/USDT", "TRX/USDT"},
        "Infra": {"LINK/USDT", "ATOM/USDT", "FIL/USDT", "STX/USDT", "IMX/USDT", "VET/USDT", "HBAR/USDT", "THETA/USDT", "EOS/USDT", "FTM/USDT", "GRT/USDT", "RUNE/USDT"},
        "Other": {"TON/USDT", "KAVA/USDT", "ZIL/USDT", "ONE/USDT", "IOTA/USDT", "CHZ/USDT", "RPL/USDT", "POL/USDT"},
    }
    MAX_PER_CATEGORY = 2

    # ── Plot config ────────────────────────────────────────
    plot_config = {
        "main_plot": {
            "ema_fast": {"color": "blue"},
            "ema_slow": {"color": "orange"},
            "bb_upperband": {"color": "gray"},
            "bb_lowerband": {"color": "gray"},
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
            "Volume": {
                "volume_sma": {"color": "gray"},
            },
        },
    }

    # ── Order types ────────────────────────────────────────
    order_types = {
        "entry": "limit",
        "exit": "limit",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }

    order_time_in_force = {"entry": "GTC", "exit": "GTC"}

    def informative_pairs(self):
        """Request 1h candles for trend alignment + market regime"""
        return [("BTC/USDT", "1h"), ("ETH/USDT", "1h"), ("BTC/USDT", "15m")]

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """Calculate all technical indicators"""

        # ── RSI ────────────────────────────────────────────
        dataframe["rsi"] = ta.RSI(dataframe)

        # ── MACD ───────────────────────────────────────────
        macd = ta.MACD(dataframe)
        dataframe["macd"] = macd["macd"]
        dataframe["macdsignal"] = macd["macdsignal"]
        dataframe["macdhist"] = macd["macdhist"]

        # ── EMA (Dynamic via hyperopt) ─────────────────────
        dataframe["ema_fast"] = ta.EMA(dataframe, timeperiod=self.buy_ema_fast.value)
        dataframe["ema_slow"] = ta.EMA(dataframe, timeperiod=self.buy_ema_slow.value)
        dataframe["ema_200"] = ta.EMA(dataframe, timeperiod=200)

        # ── Bollinger Bands ────────────────────────────────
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

        # ── ADX (Trend Strength) ───────────────────────────
        dataframe["adx"] = ta.ADX(dataframe)

        # ── Volume Analysis ────────────────────────────────
        dataframe["volume_sma"] = ta.SMA(dataframe["volume"], timeperiod=20)
        dataframe["volume_ratio"] = dataframe["volume"] / dataframe["volume_sma"]

        # ── Stochastic RSI ─────────────────────────────────
        stoch_fast = ta.STOCHF(dataframe)
        dataframe["fastd"] = stoch_fast["fastd"]
        dataframe["fastk"] = stoch_fast["fastk"]

        # ── Parabolic SAR ──────────────────────────────────
        dataframe["sar"] = ta.SAR(dataframe)

        # ── MFI (Money Flow Index) ─────────────────────────
        dataframe["mfi"] = ta.MFI(dataframe)

        # ── ATR (Volatility) ───────────────────────────────
        dataframe["atr"] = ta.ATR(dataframe)

        # ── Candlestick Patterns ───────────────────────────
        dataframe["engulfing"] = ta.CDLENGULFING(dataframe)
        dataframe["hammer"] = ta.CDLHAMMER(dataframe)
        dataframe["doji"] = ta.CDLDOJI(dataframe)

        # ── BTC Market Regime (15m informative) ───────────
        if metadata["pair"] == "BTC/USDT" and self.timeframe == "15m":
            dataframe["btc_ema_20"] = ta.EMA(dataframe, timeperiod=20)
            dataframe["btc_ema_50"] = ta.EMA(dataframe, timeperiod=50)
            dataframe["btc_rsi"] = ta.RSI(dataframe)
            dataframe["btc_change_24h"] = dataframe["close"].pct_change(96)  # 96 x 15m = 24h

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Entry signals with multiple confirmation layers

        LONG Entry:
        1. RSI oversold zone (< buy_rsi)
        2. MACD bullish (histogram > 0 or crossing up)
        3. Price above EMA support (ema_fast > ema_slow)
        4. Volume spike (volume_ratio > buy_volume_factor)
        5. ADX confirms trend (> 20)

        SHORT Entry:
        1. RSI overbought zone (> short_rsi)
        2. MACD bearish
        3. Price below EMA resistance
        4. Volume confirmation
        """

        # ── LONG Entry (tightened) ───────────────────────────
        dataframe.loc[
            (
                # RSI not overbought (required)
                (dataframe["rsi"] < self.buy_rsi.value)
                &
                # Price above 200 EMA (trend filter)
                (dataframe["close"] > dataframe["ema_200"])
                &
                # Require BOTH MACD bullish AND EMA alignment
                (
                    (dataframe["macd"] > dataframe["macdsignal"])
                    & (dataframe["ema_fast"] > dataframe["ema_slow"])
                )
                &
                # Volume above relaxed threshold
                (dataframe["volume_ratio"] > self.buy_volume_factor.value)
                &
                # Volume not zero
                (dataframe["volume"] > 0)
            ),
            "enter_long",
        ] = 1

        # ── SHORT Entry (tightened) ───────────────────────────
        dataframe.loc[
            (
                # RSI overbought (required)
                (dataframe["rsi"] > self.short_rsi.value)
                &
                # Price below 200 EMA (trend filter)
                (dataframe["close"] < dataframe["ema_200"])
                &
                # Require BOTH MACD bearish AND EMA bearish alignment
                (
                    (dataframe["macd"] < dataframe["macdsignal"])
                    & (dataframe["ema_fast"] < dataframe["ema_slow"])
                )
                &
                # Volume not zero
                (dataframe["volume"] > 0)
            ),
            "enter_short",
        ] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Exit signals

        LONG Exit:
        1. RSI overbought (> sell_rsi)
        2. MACD bearish crossover
        3. Price hits upper Bollinger Band

        SHORT Exit:
        1. RSI oversold (< exit_short_rsi)
        2. MACD bullish crossover
        """

        # ── LONG Exit ──────────────────────────────────────
        dataframe.loc[
            (
                # RSI overbought
                (dataframe["rsi"] > self.sell_rsi.value)
                &
                # MACD bearish signal
                (
                    (qtpylib.crossed_below(dataframe["macd"], dataframe["macdsignal"]))
                    | (dataframe["macdhist"] < self.sell_macd_threshold.value)
                )
                &
                # Price near upper BB
                (dataframe["bb_percent"] > 0.8)
                &
                # Volume not zero
                (dataframe["volume"] > 0)
            ),
            "exit_long",
        ] = 1

        # ── SHORT Exit ─────────────────────────────────────
        dataframe.loc[
            (
                # RSI oversold
                (dataframe["rsi"] < self.exit_short_rsi.value)
                &
                # MACD bullish crossover
                (
                    (qtpylib.crossed_above(dataframe["macd"], dataframe["macdsignal"]))
                    | (dataframe["macdhist"] > 0)
                )
                &
                # Price near lower BB
                (dataframe["bb_percent"] < 0.2)
                &
                # Volume not zero
                (dataframe["volume"] > 0)
            ),
            "exit_short",
        ] = 1

        return dataframe

    def custom_stake_amount(self, pair: str, current_time: datetime,
                            current_rate: float, proposed_stake: float,
                            min_stake: Optional[float], max_stake: float,
                            leverage: float, entry_tag: Optional[str],
                            side: str, **kwargs) -> float:
        """
        Guard: Position sizing based on:
        - ATR volatility
        - Meme pair risk
        - Market regime (BTC downtrend = smaller positions)
        - Drawdown state (losing streak = smaller positions)
        """
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        stake = proposed_stake

        # Meme pairs: smaller stake
        meme_pairs = {"PEPE/USDT", "WIF/USDT", "BONK/USDT", "FLOKI/USDT", "SHIB/USDT", "DOGE/USDT"}
        if pair in meme_pairs:
            stake *= 0.6

        # ATR volatility sizing
        if len(dataframe) >= 1 and current_rate > 0:
            last_candle = dataframe.iloc[-1]
            atr = last_candle.get("atr", 0)
            if atr > 0:
                atr_pct = atr / current_rate
                if atr_pct > 0.05:      # Very high volatility (>5%)
                    stake *= 0.35
                elif atr_pct > 0.03:    # High volatility (>3%)
                    stake *= 0.5
                elif atr_pct > 0.02:    # Medium volatility (2-3%)
                    stake *= 0.75

        # Market regime: reduce stake during BTC downtrend
        try:
            btc_df, _ = self.dp.get_analyzed_dataframe("BTC/USDT", self.timeframe)
            if len(btc_df) > 0:
                btc_last = btc_df.iloc[-1]
                btc_change = btc_last.get("btc_change_24h", 0)
                if btc_change < -0.05:
                    stake *= 0.5   # BTC -5% in 24h → half stake
                elif btc_change < -0.03:
                    stake *= 0.75  # BTC -3% in 24h → 75% stake
        except Exception:
            pass

        # Drawdown: reduce stake if many open trades are losing
        try:
            from freqtrade.persistence.trade import Trade
            open_trades = Trade.get_open_trades()
            if len(open_trades) >= 3:
                total_unrealized = sum(t.calc_profit_ratio() for t in open_trades)
                if total_unrealized < -0.02:
                    stake *= 0.7  # Losing streak → reduce stake
        except Exception:
            pass

        if min_stake:
            stake = max(stake, min_stake)
        if max_stake:
            stake = min(stake, max_stake)
        return stake

    def custom_stoploss(self, pair: str, trade, current_time,
                        current_rate: float, current_profit: float,
                        **kwargs) -> float:
        """
        v2 (2026-06-04): Profit-lock custom stoploss.

        Returns a stoploss *relative to open price* (NOT current rate) using
        freqtrade's `stoploss_from_open` helper. The bot computes:
            stoploss_price = open_rate * (1 + returned_value)
        for longs. Returning a positive number above current_profit means
        "trail profit"; returning a negative number below current_profit
        means "let it run further into profit".

        Milestones (longs):
            profit > 3%   → lock at 1.5% from open (give back up to 1.5%)
            profit > 1.5% → lock at 0.5% from open (lock in small winners)
            else          → self.stoploss (-4% hard floor)

        Shorts: same logic via is_short flag and inverted sign.
        """
        if current_profit > 0.03:
            return stoploss_from_open(0.015, current_profit, is_short=trade.is_short, leverage=trade.leverage)
        if current_profit > 0.015:
            return stoploss_from_open(0.005, current_profit, is_short=trade.is_short, leverage=trade.leverage)
        return self.stoploss

    def confirm_trade_entry(self, pair: str, order_type: str, amount: float,
                           rate: float, time_in_force: str, current_time: datetime,
                           entry_tag: Optional[str], side: str, **kwargs) -> bool:
        """
        Guard pipeline before trade entry:
        1. RSI extreme guard (existing)
        2. Market regime guard (BTC trend-based)
        3. Correlation guard (max trades per category)
        4. Drawdown circuit breaker (reduce/block on loss streaks)
        """
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if len(dataframe) < 1:
            return False

        last_candle = dataframe.iloc[-1]

        # ── Guard 1: RSI extreme (relaxed) ────────────────
        if side == "long" and last_candle["rsi"] > 80:
            return False
        if side == "short" and last_candle["rsi"] < 20:
            return False

        # ── Guard 2: Market Regime (BTC-based) ────────────
        # Block entries during extreme BTC downtrend
        try:
            btc_df, _ = self.dp.get_analyzed_dataframe("BTC/USDT", self.timeframe)
            if len(btc_df) > 0:
                btc_last = btc_df.iloc[-1]
                btc_change = btc_last.get("btc_change_24h", 0)
                btc_rsi = btc_last.get("btc_rsi", 50)
                # BTC crashed > 8% in 24h → block all entries
                if btc_change < -0.08:
                    return False
                # BTC crashed > 5% + RSI oversold → block
                if btc_change < -0.05 and btc_rsi < 30:
                    return False
        except Exception:
            pass  # If BTC data unavailable, allow trade

        # ── Guard 3: Correlation (max trades per category) ─
        try:
            from freqtrade.persistence.trade import Trade
            open_trades = Trade.get_open_trades()
            # Find category for this pair
            my_category = "Other"
            for cat, members in self.PAIR_CATEGORIES.items():
                if pair in members:
                    my_category = cat
                    break
            # Count open trades in same category
            cat_count = 0
            for t in open_trades:
                if t.pair != pair:  # Don't count same pair twice
                    for cat, members in self.PAIR_CATEGORIES.items():
                        if t.pair in members and cat == my_category:
                            cat_count += 1
                            break
            if cat_count >= self.MAX_PER_CATEGORY:
                return False
        except Exception:
            pass  # If Trade model unavailable (backtest edge case), allow

        # ── Guard 4: Drawdown Circuit Breaker ─────────────
        try:
            from freqtrade.persistence.trade import Trade
            open_trades = Trade.get_open_trades()
            total_unrealized = sum(t.calc_profit_ratio() for t in open_trades)
            open_count = len(open_trades)
            # If many trades open and total unrealized is negative → reduce
            if open_count >= 5 and total_unrealized < -0.03:
                return False  # Block new entries
        except Exception:
            pass

        return True
