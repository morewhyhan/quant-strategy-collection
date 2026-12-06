# -*- coding: utf-8 -*-
from __future__ import annotations
import logging, numpy as np, pandas as pd
import talib.abstract as ta
from datetime import datetime
from freqtrade.strategy import IStrategy, DecimalParameter, merge_informative_pair
from freqtrade.persistence import Trade

log = logging.getLogger(__name__)

# ────────── helpers ──────────
def ssl_channels(df: pd.DataFrame, length=20):
    atr = ta.ATR(df, 14)
    sma_h = df["high"].rolling(length).mean() + atr
    sma_l = df["low"].rolling(length).mean()  - atr
    hlv   = pd.Series(np.where(df["close"] > sma_h, 1,
                               np.where(df["close"] < sma_l, -1, np.nan)),
                      index=df.index).ffill()
    return (
        np.where(hlv < 0, sma_h, sma_l),
        np.where(hlv < 0, sma_l, sma_h)
    )

# ────────── strategy ──────────
class NostalgiaForInfinityV56(IStrategy):
    """
    v6.2  ·  BTC-Guard + ATR-stake
    Flip-hedge полностью удалён.
    """
    INTERFACE_VERSION = 3
    timeframe, inf_1h, inf_4h, inf_1d = "5m", "1h", "4h", "1d"
    btc_symbol = "BTC/USDT:USDT"
    startup_candle_count, can_short, stake_currency = 240, True, "USDT"

    # ─── базовые параметры ───
    minimal_roi = {"0": 0.02, "720": 0.001}
    stoploss = -1.0
    trailing_stop = True
    trailing_only_offset_is_reached = True
    trailing_stop_positive, trailing_stop_positive_offset = 0.003, 0.02

    # ─── оптимизируемые ───
    low_offset   = DecimalParameter(0.94, 0.99, default=0.975, space="buy")
    short_offset = DecimalParameter(1.03, 1.07, default=1.056, space="sell")
    min_atr_pct  = DecimalParameter(0.0032, 0.0045, default=0.0035, space="protection")
    atr_mult_s   = DecimalParameter(0.80, 1.20, default=1.158, space="sell")
    ewo_long_thr  = DecimalParameter(-2.0, 0.5, default=0.286, space="protection")
    ewo_short_thr = DecimalParameter(-3.0, -0.2, default=-0.7, space="sell")
    rsi_long_max  = DecimalParameter(25, 40, default=33, space="buy")
    rsi_short_min = DecimalParameter(65, 80, default=72, space="sell")
    tp1_thr       = DecimalParameter(0.006, 0.012, default=0.012, space="sell")

    # ─── фиксированные ───
    fast_roi_thr, atr_mult_l = 0.025, 1.50
    max_funding, time_exit_long_h = 0.0001, 23.394
    roi_steps = [(0, 0.02), (60, 0.012), (180, 0.008), (360, 0.004), (720, 0.001)]
    risk_pct = 0.003   # 0.3 % баланса на сделку (ATR-stake)

    # ─── protections ───
    @property
    def protections(self):
        return [
            {"method":"CooldownPeriod","stop_duration_candles":6},
            {"method":"StoplossGuard","lookback_period_candles":96,"trade_limit":3,
             "stop_duration_candles":24,"only_per_pair":True},
            {"method":"MaxDrawdown","lookback_period_candles":288,"trade_limit":1,
             "stop_duration_candles":96,"max_drawdown":0.12},
            {"method":"LowProfitPairs","lookback_period_candles":120,"trade_limit":2,
             "stop_duration_candles":60,"min_profit":0.01},
        ]

    # ─── static helpers ───
    @staticmethod
    def ewo(df, f=5, s=35):
        return (ta.EMA(df, f) - ta.EMA(df, s)) / df["close"] * 100

    @staticmethod
    def ichimoku_cloud(df):
        h, l = df["high"], df["low"]
        tenkan = (h.rolling(9).max() + l.rolling(9).min()) / 2
        kijun  = (h.rolling(26).max() + l.rolling(26).min()) / 2
        a = ((tenkan + kijun) / 2).shift(26)
        b = ((h.rolling(52).max() + l.rolling(52).min()) / 2).shift(26)
        return (
            pd.concat([a, b], axis=1).max(axis=1),
            pd.concat([a, b], axis=1).min(axis=1)
        )

    @classmethod
    def step_roi(cls, m):
        for t, r in reversed(cls.roi_steps):
            if m >= t:
                return r
        return 0.02

    # ─── informative TFs ───
    def informative_pairs(self):
        wl = self.dp.current_whitelist()
        pairs = [(p, tf) for p in wl for tf in (self.inf_1h, self.inf_4h, self.inf_1d)]
        pairs.append((self.btc_symbol, self.timeframe))
        return pairs

    def _inf_df(self, p, tf):
        d = self.dp.get_pair_dataframe(p, tf)
        return d if d is not None and "close" in d else None

    def informative_indicators(self, p):
        i1h, i4h, i1d = (self._inf_df(p, tf) for tf in (self.inf_1h, self.inf_4h, self.inf_1d))
        if any(x is None for x in (i1h, i4h, i1d)):
            return None, None, None

        i1h["ewo"]     = self.ewo(i1h)
        i1h["ema_200"] = ta.EMA(i1h, 200)
        i4h["sma_200"] = ta.SMA(i4h, 200)
        i1d["ema_100"] = ta.EMA(i1d, 100)

        top, bot = self.ichimoku_cloud(i4h)
        i4h["kumo_top"], i4h["kumo_bottom"] = top, bot

        ssl_d, ssl_u = ssl_channels(i1h, 20)
        i1h["ssl_down"], i1h["ssl_up"] = ssl_d, ssl_u

        return i1h, i4h, i1d

    # ─── indicators ───
    def populate_indicators(self, df: pd.DataFrame, metadata: Dict):
        df["ema_20"]   = ta.EMA(df, 20)
        df["ema_50"]   = ta.EMA(df, 50)
        df["ema_200"]  = ta.EMA(df, 200)
        df["rsi_fast"] = ta.RSI(df, 4)
        df["atr"]      = ta.ATR(df, 14)
        df["atr_pct"]  = df["atr"] / df["close"]

        up, mid, low = ta.BBANDS(df["close"], 20, 2.0, 2.0)
        df["bb_low"], df["bb_mid"], df["bb_high"] = low, mid, up

        df["med_atr_pct"] = df["atr_pct"].rolling(288, min_periods=50).median()
        df["vol_mult"] = np.select(
            [df["med_atr_pct"] < 0.0025, df["med_atr_pct"] > 0.005],
            [0.8, 1.3],
            1.0
        )

        i1h, i4h, i1d = self.informative_indicators(metadata["pair"])
        if i1h is None:
            return df

        df = merge_informative_pair(df, i1h, self.timeframe, self.inf_1h)
        df = merge_informative_pair(df, i4h, self.timeframe, self.inf_4h)
        df = merge_informative_pair(df, i1d, self.timeframe, self.inf_1d)

        fr = f"funding_rate_{self.inf_1h}"
        if fr in df.columns:
            df["funding_rate"] = df[fr].ffill()

        return df

    # ─── BTC-guard util ───
    def btc_fast_drop(self) -> bool:
        btc = self.dp.get_pair_dataframe(self.btc_symbol, self.timeframe)
        return bool(btc is not None and len(btc) >= 4 and
                    btc["close"].pct_change(3).iloc[-1] < -0.01)

    # ─── entries ───
    def populate_entry_trend(self, df: pd.DataFrame, metadata: Dict):
        df[["enter_long", "enter_short"]] = 0
        df["enter_tag"] = None

        need_cols = [
            f"close_{self.inf_4h}", f"sma_200_{self.inf_4h}",
            f"kumo_top_{self.inf_4h}", f"kumo_bottom_{self.inf_4h}",
            f"close_{self.inf_1d}", f"ema_100_{self.inf_1d}",
            f"ewo_{self.inf_1h}"
        ]
        if not all(c in df.columns for c in need_cols):
            return df

        trend_up = df[f"close_{self.inf_4h}"] > df[f"sma_200_{self.inf_4h}"]
        in_kumo  = (
            (df[f"close_{self.inf_4h}"] < df[f"kumo_top_{self.inf_4h}"]) &
            (df[f"close_{self.inf_4h}"] > df[f"kumo_bottom_{self.inf_4h}"])
        )
        kumo_bull = df[f"close_{self.inf_4h}"] > df[f"kumo_top_{self.inf_4h}"]
        kumo_bear = df[f"close_{self.inf_4h}"] < df[f"kumo_bottom_{self.inf_4h}"]

        bear_reg = df.apply(self.market_bear, axis=1)
        vol_ok   = df["atr_pct"] > self.min_atr_pct.value
        ewo_ok   = df[f"ewo_{self.inf_1h}"] > self.ewo_long_thr.value

        long_cond = (
            (trend_up | kumo_bull | in_kumo) &
            vol_ok & ewo_ok &
            (df["rsi_fast"] < 35) &
            (df["close"] < df["ema_50"] * self.low_offset.value) &
            df.apply(lambda r: self.funding_ok(r, "long"), axis=1)
        )

        short_cond = (
            (bear_reg | kumo_bear) & vol_ok &
            (df[f"ewo_{self.inf_1h}"] < -1.5) &
            (df["rsi_fast"] > 70) &
            (df["close"] > df["ema_20"] * self.short_offset.value) &
            df.apply(lambda r: self.funding_ok(r, "short"), axis=1)
        )

        df.loc[long_cond,  ["enter_long",  "enter_tag"]] = [1, "long"]
        df.loc[short_cond, ["enter_short", "enter_tag"]] = [1, "short_pb"]
        return df

    # ─── trailing / exit trend ───
    def populate_exit_trend(self, df: pd.DataFrame, metadata: Dict):
        df[["exit_long", "exit_short"]] = 0
        df["trailing_stop_positive_offset"] = df.apply(
            lambda r: (self.atr_mult_s.value if r["enter_tag"] == "short_pb"
                       else self.atr_mult_l) * r["atr"], axis=1
        )
        df["trailing_stop_positive"] = df["trailing_stop_positive_offset"] * 0.25

        # Теперь «exit_signal» ток при RSI>90 (ранее было 85) и RSI<10 (ранее 15)
        df.loc[df["rsi_fast"] > 90, "exit_long"]  = 1
        df.loc[df["rsi_fast"] < 10, "exit_short"] = 1

        return df

    # ─── custom exit ───
    def custom_exit(self, pair: str, trade: Trade,
                    current_time: datetime, current_rate: float,
                    current_profit: float, **kw) -> str | None:

        held = current_time - trade.open_date
        if trade.is_short:
            if current_profit > 0.02:
                return "tp_short_2"
            if current_profit > self.tp1_thr.value:
                return "tp_short_1"
            if held > pd.Timedelta(hours=8):
                return "time_exit_short"
        else:
            if held > pd.Timedelta(hours=2) and current_profit > self.fast_roi_thr:
                return "tp_long_fast"
            if held > pd.Timedelta(hours=self.time_exit_long_h):
                return "time_exit_long"
        return None

    # ─── custom stoploss ───
    def custom_stoploss(self, pair: str, trade: Trade,
                        current_time: datetime, current_rate: float,
                        current_profit: float, **kw) -> float:

        df = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if df is None or df.empty:
            return -0.07

        atr = df["atr"].iloc[-1]
        mult = self.atr_mult_s.value if trade.is_short else self.atr_mult_l
        sl = -mult * atr / trade.open_rate

        # break-even для лонгов после fast ROI
        if not trade.is_short and current_profit > self.fast_roi_thr:
            sl = max(sl, -0.001)
        return max(sl, -0.07)

    # ─── custom entry amount (ATR-stake) ───
    def custom_entry_amount(self, pair: str, current_price: float,
                             current_time: datetime, current_funds: float, **kw) -> float:
        df = self.dp.get_pair_dataframe(pair, self.timeframe)
        if df is None or df.empty:
            return 0.0
        atr_pct = df["atr_pct"].iloc[-1]
        if atr_pct <= 0:
            return 0.0
        stake = self.wallets.get_total("USDT") * self.risk_pct / atr_pct
        return min(stake, current_funds)

    # ─── helpers for entry logic ───
    def market_bear(self, r: pd.Series) -> bool:
        return (
            r[f"close_{self.inf_4h}"] < r[f"sma_200_{self.inf_4h}"]
            and r[f"close_{self.inf_1d}"] < r[f"ema_100_{self.inf_1d}"]
        )

    def funding_ok(self, r: pd.Series, side: str) -> bool:
        fr = r.get("funding_rate", 0.0)
        return fr <= self.max_funding if side == "long" else fr >= self.max_funding
