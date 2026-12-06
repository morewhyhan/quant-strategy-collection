from __future__ import annotations

from datetime import datetime

import talib.abstract as ta
from pandas import DataFrame

import freqtrade.vendor.qtpylib.indicators as qtpylib
from freqtrade.persistence import Trade
from freqtrade.strategy import IStrategy

from threading import Lock
from typing import Any

import requests


class SmartVolumeSurgeStrategy(IStrategy):
    """V6b: 严选版 — 仅趋势市(regime==2/ADX>25)+vol>4.0+持续放量+RSI窄带+不对称退出(TP2.5-3%/cut-0.8%)"""
    INTERFACE_VERSION = 3
    timeframe = "5m"
    can_short = True
    startup_candle_count: int = 200

    minimal_roi = {"0": 0.04, "60": 0.02, "120": 0.01, "240": 0.005}
    stoploss = -0.05

    trailing_stop = False
    trailing_stop_positive = 0.0
    trailing_stop_positive_offset = 0.0
    trailing_only_offset_is_reached = False

    order_time_in_force = {"entry": "gtc", "exit": "gtc"}

    data_fresh_max_candles: int = 2
    data_fresh_observe_after: int = 3
    data_fresh_recover_ok_streak: int = 10

    entry_offset_bps_min: int = 1
    entry_offset_bps_max: int = 5
    entry_offset_bps_default: int = 2
    entry_offset_max_bps: int = 8

    coingecko_top50_enabled: bool = False
    coingecko_cache_ttl: int = 3600

    consecutive_loss_threshold: int = 3
    loss_reduce_leverage: float = 1.0

    def bot_start(self, **kwargs) -> None:
        self._data_fresh_failures = 0
        self._data_fresh_ok_streak = 0
        self._data_fresh_observing = False
        try:
            self.exchange.cancel_all_orders()
        except Exception:
            pass

    @staticmethod
    def _timeframe_seconds(tf: str) -> int:
        if not tf:
            return 0
        u = tf[-1]
        try:
            v = int(tf[:-1])
        except ValueError:
            return 0
        if u == "m":
            return v * 60
        if u == "h":
            return v * 60 * 60
        if u == "d":
            return v * 24 * 60 * 60
        return 0

    def _is_data_fresh(self, pair: str, current_time: datetime) -> bool:
        df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if df is None or df.empty:
            return False
        last = df.iloc[-1]
        candle_time = last.get("date") if "date" in df.columns else last.name
        if hasattr(candle_time, "to_pydatetime"):
            candle_time = candle_time.to_pydatetime()
        if not isinstance(candle_time, datetime):
            return False
        if candle_time.tzinfo is None and current_time.tzinfo is not None:
            candle_time = candle_time.replace(tzinfo=current_time.tzinfo)
        tf_s = self._timeframe_seconds(self.timeframe)
        if tf_s <= 0:
            return True
        max_s = tf_s * max(1, int(self.data_fresh_max_candles))
        return (current_time - candle_time).total_seconds() <= max_s

    def confirm_trade_entry(self, pair, order_type, amount, rate, time_in_force,
                            current_time, entry_tag, side, **kwargs) -> bool:
        if not self._is_data_fresh(pair, current_time):
            self._data_fresh_failures = int(getattr(self, "_data_fresh_failures", 0)) + 1
            self._data_fresh_ok_streak = 0
            if self._data_fresh_failures >= int(self.data_fresh_observe_after):
                self._data_fresh_observing = True
            return False
        self._data_fresh_ok_streak = int(getattr(self, "_data_fresh_ok_streak", 0)) + 1
        if getattr(self, "_data_fresh_observing", False):
            if self._data_fresh_ok_streak < int(self.data_fresh_recover_ok_streak):
                return False
            self._data_fresh_failures = 0
            self._data_fresh_observing = False
        df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if df is None or df.empty:
            return False
        last = df.iloc[-1]
        if float(last.get("volume") or 0.0) <= 0:
            return False
        return True

    def _entry_offset_bps(self, pair: str) -> int:
        return int(self.entry_offset_bps_default)

    def _price_to_precision(self, pair: str, price: float) -> float:
        try:
            return float(self.exchange.price_to_precision(pair, price))
        except Exception:
            return float(price)

    def custom_entry_price(self, pair, trade, current_time, proposed_rate,
                           entry_tag, side, **kwargs) -> float:
        proposed_rate = float(proposed_rate)
        bps = float(self._entry_offset_bps(pair))
        max_bps = float(self.entry_offset_max_bps)
        if side == "short":
            target = proposed_rate * (1.0 + bps / 10000.0)
        else:
            target = proposed_rate * (1.0 - bps / 10000.0)
        if side == "short":
            target = min(target, proposed_rate * (1.0 + max_bps / 10000.0))
        else:
            target = max(target, proposed_rate * (1.0 - max_bps / 10000.0))
        return self._price_to_precision(pair, target)

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["ema_fast"] = ta.EMA(dataframe, timeperiod=20)
        dataframe["ema_slow"] = ta.EMA(dataframe, timeperiod=50)
        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)
        dataframe["atr"] = ta.ATR(dataframe, timeperiod=14)
        dataframe["adx"] = ta.ADX(dataframe, timeperiod=14)
        dataframe["vol_mean"] = dataframe["volume"].rolling(20).mean()
        dataframe["vol_ratio"] = (dataframe["volume"] / dataframe["vol_mean"]).replace([float("inf")], 0.0)
        dataframe["regime"] = 0
        dataframe.loc[dataframe["adx"].between(15, 25), "regime"] = 1
        dataframe.loc[dataframe["adx"] > 25, "regime"] = 2
        dataframe["vol_ratio_sma3"] = dataframe["vol_ratio"].rolling(3).mean()
        dataframe["vol_sustained"] = dataframe["vol_ratio_sma3"] > 1.5
        dataframe["trend_up"] = dataframe["ema_fast"] > dataframe["ema_slow"]
        dataframe["trend_down"] = dataframe["ema_fast"] < dataframe["ema_slow"]
        dataframe["candle_green"] = dataframe["close"] > dataframe["open"]
        dataframe["candle_red"] = dataframe["close"] < dataframe["open"]
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # V6b: 严选版 — 仅趋势市(regime==2/ADX>25) + vol>4 + 持续放量 + RSI窄带 + 趋势对齐
        # (0713 A/B回测选定: PF 0.75->0.82, 回撤 35.5%->9.4%, 只做减法)
        vol_filter = (dataframe["atr"] / dataframe["close"]) < 0.08
        base_vol = (dataframe["vol_ratio"] > 4.0) & dataframe["vol_sustained"] & vol_filter

        trend_long = (
            base_vol
            & (dataframe["regime"] == 2)
            & dataframe["trend_up"]
            & (dataframe["close"] > dataframe["ema_fast"])
            & dataframe["rsi"].between(50, 60)
            & (dataframe["adx"] > 25)
        )
        trend_short = (
            base_vol
            & (dataframe["regime"] == 2)
            & dataframe["trend_down"]
            & (dataframe["close"] < dataframe["ema_fast"])
            & dataframe["rsi"].between(40, 50)
            & (dataframe["adx"] > 25)
        )

        dataframe.loc[trend_long, ("enter_long", "enter_tag")] = (1, "v6b_long")
        dataframe.loc[trend_short, ("enter_short", "enter_tag")] = (1, "v6b_short")
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        exit_long = (
            qtpylib.crossed_below(dataframe["close"], dataframe["ema_fast"])
            & (dataframe["rsi"] > 55)
            & (dataframe["vol_ratio"] < 1.0)
        )
        dataframe.loc[exit_long, ("exit_long", "exit_tag")] = (1, "trend_fade_long")
        exit_short = (
            qtpylib.crossed_above(dataframe["close"], dataframe["ema_fast"])
            & (dataframe["rsi"] < 45)
            & (dataframe["vol_ratio"] < 1.0)
        )
        dataframe.loc[exit_short, ("exit_short", "exit_tag")] = (1, "trend_fade_short")
        return dataframe

    def custom_exit(self, pair, trade, current_time, current_rate, current_profit, **kwargs):
        df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if df is None or df.empty:
            return None
        last = df.iloc[-1]
        if trade.open_rate and trade.max_rate and trade.min_rate:
            open_r = float(trade.open_rate)
            if trade.is_short:
                max_p = (open_r - float(trade.min_rate)) / open_r * float(trade.leverage)
            else:
                max_p = (float(trade.max_rate) - open_r) / open_r * float(trade.leverage)
        else:
            max_p = current_profit
        if max_p > 0.02 and current_profit < 0.002:
            return "lock_profit_breakeven"
        if trade.is_short:
            if current_profit > 0.03 and last["rsi"] < 30:
                return "tp_rsi_short"
            if current_profit > 0.025 and last["close"] > last["ema_fast"]:
                return "tp_trend_short"
            if current_profit < -0.008:
                return "cut_loss_short"
            return None
        if current_profit > 0.03 and last["rsi"] > 70:
            return "tp_rsi_long"
        if current_profit > 0.025 and last["close"] < last["ema_fast"]:
            return "tp_trend_long"
        if current_profit < -0.008:
            return "cut_loss_long"
        return None

    def custom_stake_amount(self, pair, current_time, current_rate, proposed_stake,
                            min_stake, max_stake, leverage, entry_tag, side, **kwargs):
        return float(proposed_stake)

    def leverage(self, pair, current_time, current_rate, proposed_leverage,
                 max_leverage, entry_tag, side, **kwargs):
        df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if df is None or df.empty:
            return 1.0
        last = df.iloc[-1]
        close = float(last["close"])
        atr = float(last.get("atr", 0.0) or 0.0)
        vol = (atr / close) if close > 0 else 0.0
        if vol >= 0.02:
            base = 1.0
        elif vol >= 0.012:
            base = 2.0
        else:
            base = 2.0
        closed = Trade.get_trades_proxy(is_open=False)
        if closed:
            sc = sorted([t for t in closed if t.close_date], key=lambda t: t.close_date, reverse=True)
            recent = sc[:max(1, int(self.consecutive_loss_threshold))]
            if sum(1 for t in recent if (t.close_profit or 0) < 0) >= self.consecutive_loss_threshold:
                base = min(base, float(self.loss_reduce_leverage))
        return float(max(1.0, min(base, max_leverage, 2.0)))
