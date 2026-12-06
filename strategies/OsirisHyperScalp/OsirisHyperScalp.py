"""
OsirisHyperScalp — Adaptive Score-Based Scalper
=================================================
TARGET: 10+ trades/day | 70%+ WR | 2:1 R:R

APPROACH: Score-based entry system.
  Instead of requiring ALL conditions simultaneously (too few trades),
  each indicator contributes points. Enter when score >= threshold.

  Different combinations of signals can trigger entries,
  maximizing opportunity while maintaining quality.

SIGNALS (each worth 1-2 points):
  1. 5m Trend alignment (EMA fast > slow)     → +2
  2. 5m MACD bullish/bearish                  → +1
  3. RSI in sweet zone                        → +1
  4. RSI momentum (rising/falling)            → +1
  5. Price near 1m EMA (pullback zone)        → +1
  6. Volume above average                     → +1
  7. Candle color confirmation                → +1
  8. Pullback exhaustion (consec candles)     → +1
  9. ATR squeeze (low vol precedes moves)     → +1
  Max possible score: 10 per side

EXITS:
  TP = RR_mult x SL (hard ratio, default 2:1)
  SL = ATR-based (adaptive to volatility)
  Timeout = max hold minutes
  Breakeven move after partial profit
"""

import logging
from datetime import datetime

import numpy as np
import pandas as pd
from pandas import DataFrame

from freqtrade.persistence import Trade
from freqtrade.strategy import (
    IStrategy,
    DecimalParameter,
    IntParameter,
    merge_informative_pair,
)
import talib.abstract as ta

logger = logging.getLogger(__name__)


class OsirisHyperScalp(IStrategy):
    INTERFACE_VERSION = 3
    can_short = True
    timeframe = "1m"

    stoploss = -0.05
    minimal_roi = {"0": 100}
    trailing_stop = False
    use_custom_stoploss = True
    startup_candle_count = 300
    process_only_new_candles = True

    # ═══════════════════════════════════════════════════════════════════
    # RISK MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════
    sl_atr_mult = DecimalParameter(
        0.5, 3.0, default=1.5, decimals=1, space="sell", optimize=True
    )
    tp_rr = DecimalParameter(
        1.5, 3.5, default=2.0, decimals=1, space="sell", optimize=True
    )
    sl_max_pct = DecimalParameter(
        0.2, 1.2, default=0.6, decimals=1, space="sell", optimize=True
    )
    be_trigger = DecimalParameter(
        0.5, 1.5, default=1.0, decimals=1, space="sell", optimize=True
    )

    # ═══════════════════════════════════════════════════════════════════
    # TREND FILTER (5m)
    # ═══════════════════════════════════════════════════════════════════
    trend_ema_fast = IntParameter(5, 15, default=8, space="buy", optimize=True)
    trend_ema_slow = IntParameter(15, 40, default=21, space="buy", optimize=True)

    # ═══════════════════════════════════════════════════════════════════
    # SCORE SYSTEM PARAMETERS
    # ═══════════════════════════════════════════════════════════════════
    score_threshold = IntParameter(3, 8, default=5, space="buy", optimize=True)

    rsi_period = IntParameter(4, 14, default=6, space="buy", optimize=True)
    rsi_bull_min = IntParameter(30, 55, default=40, space="buy", optimize=True)
    rsi_bull_max = IntParameter(55, 80, default=65, space="buy", optimize=True)
    rsi_bear_min = IntParameter(20, 45, default=35, space="buy", optimize=True)
    rsi_bear_max = IntParameter(45, 70, default=60, space="buy", optimize=True)

    ema_prox_pct = DecimalParameter(
        0.05, 0.5, default=0.15, decimals=2, space="buy", optimize=True
    )
    vol_mult = DecimalParameter(0.5, 2.5, default=1.0, decimals=1, space="buy", optimize=True)
    pullback_bars = IntParameter(1, 5, default=2, space="buy", optimize=True)
    atr_squeeze = DecimalParameter(
        0.3, 0.9, default=0.6, decimals=1, space="buy", optimize=True
    )

    max_hold_min = IntParameter(3, 45, default=15, space="sell", optimize=True)
    cooldown_min = IntParameter(0, 10, default=2, space="buy", optimize=True)
    session_start = IntParameter(0, 12, default=0, space="buy", optimize=True)
    session_end = IntParameter(12, 24, default=24, space="buy", optimize=True)

    _last_entry_time: dict = {}

    # ═══════════════════════════════════════════════════════════════════
    # INFORMATIVE PAIRS
    # ═══════════════════════════════════════════════════════════════════
    def informative_pairs(self):
        pairs = self.dp.current_whitelist() if self.dp else []
        return [(p, "5m") for p in pairs]

    # ═══════════════════════════════════════════════════════════════════
    # INDICATORS
    # ═══════════════════════════════════════════════════════════════════
    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # ── 1m RSI ───────────────────────────────────────────────────
        for p in range(4, 15):
            dataframe[f"rsi_{p}"] = ta.RSI(dataframe, timeperiod=p)

        # ── 1m EMAs ──────────────────────────────────────────────────
        for p in [5, 8, 10, 13, 15, 20]:
            dataframe[f"ema1m_{p}"] = ta.EMA(dataframe, timeperiod=p)

        # ── ATR ──────────────────────────────────────────────────────
        dataframe["atr"] = ta.ATR(dataframe, timeperiod=14)
        dataframe["atr_pct"] = dataframe["atr"] / dataframe["close"] * 100
        dataframe["atr_sma"] = ta.SMA(dataframe["atr"], timeperiod=50)
        dataframe["atr_ratio"] = dataframe["atr"] / dataframe["atr_sma"].replace(0, np.nan)

        # ── Volume ───────────────────────────────────────────────────
        dataframe["vol_sma_20"] = ta.SMA(dataframe["volume"], timeperiod=20)

        # ── Candle data ──────────────────────────────────────────────
        dataframe["is_green"] = (dataframe["close"] > dataframe["open"]).astype(int)
        dataframe["is_red"] = (dataframe["close"] < dataframe["open"]).astype(int)

        # ── Consecutive same-color (vectorized) ──────────────────────
        consec_red = pd.Series(0, index=dataframe.index)
        for i in range(1, 6):
            consec_red = consec_red + dataframe["is_red"].shift(i).fillna(0).astype(int)
        dataframe["consec_red"] = consec_red

        consec_green = pd.Series(0, index=dataframe.index)
        for i in range(1, 6):
            consec_green = consec_green + dataframe["is_green"].shift(i).fillna(0).astype(int)
        dataframe["consec_green"] = consec_green

        # ── Hour ─────────────────────────────────────────────────────
        dataframe["hour"] = pd.to_datetime(dataframe["date"]).dt.hour

        # ── 5m Trend (merged) ────────────────────────────────────────
        inf_5m = self.dp.get_pair_dataframe(
            pair=metadata["pair"], timeframe="5m"
        )
        if not inf_5m.empty:
            for p in range(5, 41):
                inf_5m[f"ema5m_{p}"] = ta.EMA(inf_5m, timeperiod=p)
            inf_5m["macd5m"] = ta.MACD(inf_5m)["macd"]
            inf_5m["macd5m_signal"] = ta.MACD(inf_5m)["macdsignal"]

            cols = ["date"] + [f"ema5m_{p}" for p in range(5, 41)]
            cols += ["macd5m", "macd5m_signal"]
            m5 = merge_informative_pair(
                dataframe, inf_5m[cols], self.timeframe, "5m", ffill=True,
            )
            for p in range(5, 41):
                dataframe[f"ema5m_{p}"] = m5[f"ema5m_{p}_5m"].values
            dataframe["macd5m"] = m5["macd5m_5m"].values
            dataframe["macd5m_sig"] = m5["macd5m_signal_5m"].values
        else:
            for p in range(5, 41):
                dataframe[f"ema5m_{p}"] = dataframe["close"]
            dataframe["macd5m"] = 0
            dataframe["macd5m_sig"] = 0

        return dataframe

    # ═══════════════════════════════════════════════════════════════════
    # ENTRY — Score-Based System
    # ═══════════════════════════════════════════════════════════════════
    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        ef = int(self.trend_ema_fast.value)
        es = int(self.trend_ema_slow.value)
        rp = int(self.rsi_period.value)
        vm = float(self.vol_mult.value)
        prox = float(self.ema_prox_pct.value) / 100.0
        pb = int(self.pullback_bars.value)
        sq = float(self.atr_squeeze.value)
        thresh = int(self.score_threshold.value)
        ss = int(self.session_start.value)
        se = int(self.session_end.value)

        rsi = dataframe[f"rsi_{rp}"]
        ema_f5 = dataframe[f"ema5m_{ef}"]
        ema_s5 = dataframe[f"ema5m_{es}"]

        # Pick closest 1m EMA for proximity
        ema_opts = [5, 8, 10, 13, 15, 20]
        ema_key = min(ema_opts, key=lambda x: abs(x - ef))
        ema_prox = dataframe[f"ema1m_{ema_key}"]

        has_data = rsi.notna() & (dataframe["volume"] > 0)

        # Session
        if ss < se:
            session_ok = (dataframe["hour"] >= ss) & (dataframe["hour"] < se)
        else:
            session_ok = (dataframe["hour"] >= ss) | (dataframe["hour"] < se)

        vol_sma = dataframe["vol_sma_20"]
        dist = (dataframe["close"] - ema_prox) / ema_prox

        # ═══════ LONG SCORE ═══════
        ls = pd.Series(0, index=dataframe.index, dtype="int32")
        ls = ls + np.where(ema_f5 > ema_s5, 2, 0).astype("int32")
        ls = ls + np.where(dataframe["macd5m"] > dataframe["macd5m_sig"], 1, 0).astype("int32")
        ls = ls + np.where(
            (rsi >= self.rsi_bull_min.value) & (rsi <= self.rsi_bull_max.value), 1, 0
        ).astype("int32")
        ls = ls + np.where(rsi > rsi.shift(1), 1, 0).astype("int32")
        ls = ls + np.where((dist >= -prox) & (dist <= prox * 0.5), 1, 0).astype("int32")
        ls = ls + np.where(dataframe["volume"] > vol_sma * vm, 1, 0).astype("int32")
        ls = ls + np.where(dataframe["is_green"] == 1, 1, 0).astype("int32")
        ls = ls + np.where(
            (dataframe["consec_red"].shift(1) >= pb) & (dataframe["is_green"] == 1), 1, 0
        ).astype("int32")
        ls = ls + np.where(dataframe["atr_ratio"] < sq, 1, 0).astype("int32")

        # ═══════ SHORT SCORE ═══════
        ss_score = pd.Series(0, index=dataframe.index, dtype="int32")
        ss_score = ss_score + np.where(ema_f5 < ema_s5, 2, 0).astype("int32")
        ss_score = ss_score + np.where(dataframe["macd5m"] < dataframe["macd5m_sig"], 1, 0).astype("int32")
        ss_score = ss_score + np.where(
            (rsi >= self.rsi_bear_min.value) & (rsi <= self.rsi_bear_max.value), 1, 0
        ).astype("int32")
        ss_score = ss_score + np.where(rsi < rsi.shift(1), 1, 0).astype("int32")
        ss_score = ss_score + np.where((dist <= prox) & (dist >= -prox * 0.5), 1, 0).astype("int32")
        ss_score = ss_score + np.where(dataframe["volume"] > vol_sma * vm, 1, 0).astype("int32")
        ss_score = ss_score + np.where(dataframe["is_red"] == 1, 1, 0).astype("int32")
        ss_score = ss_score + np.where(
            (dataframe["consec_green"].shift(1) >= pb) & (dataframe["is_red"] == 1), 1, 0
        ).astype("int32")
        ss_score = ss_score + np.where(dataframe["atr_ratio"] < sq, 1, 0).astype("int32")

        # ═══════ APPLY ═══════
        dataframe.loc[has_data & session_ok & (ls >= thresh), "enter_long"] = 1
        dataframe.loc[has_data & session_ok & (ss_score >= thresh), "enter_short"] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        return dataframe

    # ═══════════════════════════════════════════════════════════════════
    # TRADE MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════
    def confirm_trade_entry(
        self, pair, order_type, amount, rate, time_in_force,
        current_time, entry_tag, side, **kwargs,
    ) -> bool:
        cd = int(self.cooldown_min.value)
        if cd > 0:
            last = self._last_entry_time.get(pair)
            if last is not None:
                if (current_time - last).total_seconds() < cd * 60:
                    return False
        self._last_entry_time[pair] = current_time
        return True

    def custom_stoploss(
        self, pair, trade: Trade, current_time,
        current_rate: float, current_profit: float,
        after_fill: bool, **kwargs,
    ) -> float:
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if dataframe.empty:
            return -1

        last = dataframe.iloc[-1]
        atr_pct = last.get("atr_pct", 0.5)

        sl = atr_pct * float(self.sl_atr_mult.value) / 100.0
        max_sl = float(self.sl_max_pct.value) / 100.0
        sl = min(sl, max_sl)

        be = float(self.be_trigger.value)
        if be > 0 and current_profit >= sl * be:
            return -0.001

        return -sl

    def custom_exit(
        self, pair, trade: Trade, current_time, current_rate,
        current_profit, **kwargs,
    ):
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if dataframe.empty:
            return None

        last = dataframe.iloc[-1]
        atr_pct = last.get("atr_pct", 0.5)
        sl = min(
            atr_pct * float(self.sl_atr_mult.value) / 100.0,
            float(self.sl_max_pct.value) / 100.0,
        )
        tp = sl * float(self.tp_rr.value)

        if current_profit >= tp:
            return "scalp_tp"

        if trade.open_date_utc:
            elapsed = (current_time - trade.open_date_utc).total_seconds() / 60
            if elapsed >= int(self.max_hold_min.value):
                return "scalp_timeout"

        return None

    def leverage(
        self, pair, current_time, current_rate, proposed_leverage,
        max_leverage, entry_tag, side, **kwargs,
    ) -> float:
        return 1.0
