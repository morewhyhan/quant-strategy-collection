"""
NFIAIWrapperStrategy - NFI + AI 优化版策略

基于文档 nfi_ai_优化方案文档.md 设计：
- 保留 NFI X7 原版核心逻辑
- 叠加 FreqAI 入场过滤（1h/4h 多周期特征）
- AI 坏单提前退出
- 动态止损 + 盈利保护
- 模块化风控层

AI 角色：仅过滤，不生成信号
关闭 AI：移除 config 中的 freqai.enabled 即可回退到纯 NFI 行为
"""

import logging
from functools import reduce

import talib.abstract as ta
import pandas as pd
from pandas import DataFrame

# 继承 NFI X7 原版，保持核心逻辑不变
from NostalgiaForInfinityX7 import NostalgiaForInfinityX7


log = logging.getLogger(__name__)


class NFIAIWrapperStrategy(NostalgiaForInfinityX7):
    """
    NFI + AI Wrapper 策略

    层级架构：
    1. NFI 原版 (5m) - 买入/卖出信号生成
    2. FreqAI 过滤层 (1h/4h) - 入场过滤、坏单识别
    3. 模块化风控层 - 动态止损/止盈、时间止损、盈利保护
    """

    # ============================================================
    # FreqAI 配置
    # ============================================================

    # freqai.feature_parameters 中配置了 include_timeframes: ["5m", "1h", "4h"]
    # 本策略自动利用这些多周期数据进行特征工程

    # ============================================================
    # 风控参数（可配置）
    # ============================================================

    # 功能开关：Phase 1 只启用硬风控，AI 退出和小亏损保护先观察/关闭
    enable_hard_risk = True
    enable_ai_bad_exit = False
    enable_small_loss_exit = False
    enable_profit_protection = False

    # 最大亏损硬退出：两年代表性矩阵中 HR20_168h 的收益/回撤平衡最好
    max_drawdown_threshold = -0.20

    # 分层时间风控
    loss_time_exit_bars_1 = 288       # 24h
    loss_time_profit_1 = -0.07        # 亏损超过 -7%
    loss_time_exit_bars_2 = 576       # 48h
    loss_time_profit_2 = -0.04        # 亏损超过 -4%
    stale_time_exit_bars = 2016       # 168h
    stale_profit_threshold = 0.005    # 长时间还没赚到 0.5%

    # AI 辅助退出参数。默认关闭，Phase 3 再单独验证。
    ai_exit_min_bars = 144            # 12h
    ai_bad_return_max = 0.008
    ai_bad_return_only_max = 0.003
    ai_bad_drawdown_max = -0.025
    ai_exit_require_htf_weak = True

    # AI 入场过滤阈值。当前 LightGBMRegressor 使用单收益目标时，
    # strong 信号只按最低收益预期过滤，weak 信号要求更高确认。
    ai_strong_min_return = 0.003
    ai_weak_min_return = 0.012
    ai_weak_min_drawdown = -0.025
    ai_strong_bad_return = 0.006
    ai_strong_bad_drawdown = -0.04

    # 兼容旧参数名
    time_resistance_5m = loss_time_exit_bars_1

    # 小亏损退出阈值（避免死扛）
    small_loss_exit_threshold = -0.02  # -2%

    # 盈利保护启动阈值
    profit_protection_trigger = 0.03

    # 盈利保护：浮盈回落比例
    profit_promise_ratio = 0.5  # 回落到最高点的 50%

    # ============================================================
    # FreqAI 特征工程 - 展开特征（按周期展开）
    # ============================================================

    def feature_engineering_expand_all(self, dataframe: DataFrame, period: int, metadata: dict, **kwargs) -> DataFrame:
        """
        展开特征：每对 (timeframe, indicator_period) 都会调用一次。

        放入不需要先验知识的基础技术指标。
        FreqAI 会自动将这些特征按 include_timeframes, include_shifted_candles 等展开。
        """
        # 动量指标
        dataframe["%-rsi-period"] = ta.RSI(dataframe, timeperiod=period)
        dataframe["%-mfi-period"] = ta.MFI(dataframe, timeperiod=period)
        dataframe["%-adx-period"] = ta.ADX(dataframe, timeperiod=period)
        dataframe["%-cci-period"] = ta.CCI(dataframe, timeperiod=period)
        dataframe["%-roc-period"] = ta.ROC(dataframe, timeperiod=period)
        dataframe["%-willr-period"] = ta.WILLR(dataframe, timeperiod=period)

        # 随机指标
        try:
            stoch = ta.STOCHRSI(dataframe, timeperiod=period)
            dataframe["%-fastd-period"] = stoch["fastd"]
            dataframe["%-fastk-period"] = stoch["fastk"]
        except Exception:
            dataframe["%-fastd-period"] = 50.0
            dataframe["%-fastk-period"] = 50.0

        # 价格位置指标
        dataframe["%-ema_diff-period"] = (
            dataframe["close"] - ta.EMA(dataframe, timeperiod=period)
        ) / dataframe["close"].replace(0, float("nan"))

        # 布林带位置
        bb = ta.BBANDS(dataframe, timeperiod=period)
        bbp = (dataframe["close"] - bb["lowerband"]) / (
            bb["upperband"] - bb["lowerband"]
        ).replace(0, float("nan"))
        dataframe["%-bb_position-period"] = bbp

        # ATR 波动率
        dataframe["%-atr-period"] = ta.ATR(dataframe, timeperiod=period)
        dataframe["%-atr_pct-period"] = (
            ta.ATR(dataframe, timeperiod=period) / dataframe["close"].replace(0, float("nan"))
        )

        return dataframe

    # ============================================================
    # FreqAI 特征工程 - 标准特征（不展开）
    # ============================================================

    def feature_engineering_standard(self, dataframe: DataFrame, metadata: dict, **kwargs) -> DataFrame:
        """
        非展开特征：每个 pair/timeframe 只调用一次。

        放入已有的 NFI 风控列和市场状态特征。
        """
        # NFI 保护状态
        for col in ["protections_long_global", "protections_short_global", "num_empty_288"]:
            if col in dataframe.columns:
                dataframe["%-" + col] = dataframe[col].fillna(0).astype(float)

        # 时间特征（帮助模型学习日内周期）
        dataframe["%-hour_of_day"] = dataframe["date"].dt.hour
        dataframe["%-day_of_week"] = dataframe["date"].dt.dayofweek

        # 高周期弱势确认所需的原始列。FreqAI 会把 4h dataframe 的这些列
        # 合并回主周期，后续 AI 退出可以优先读取 *_4h 列。
        dataframe["ema_50"] = ta.EMA(dataframe, timeperiod=50)
        dataframe["ema_200"] = ta.EMA(dataframe, timeperiod=200)

        return dataframe

    # ============================================================
    # FreqAI 标签定义
    # ============================================================

    def set_freqai_targets(self, dataframe: DataFrame, metadata: dict, **kwargs) -> DataFrame:
        """
        训练标签：
        未来 label_period_candles 根 K 线内的最大收益率。

        当前 FreqAI LightGBMRegressor 只支持单目标回归，所以先保持一个
        可训练的主目标。回撤预测读取逻辑保留为兼容路径，后续可接入
        多输出模型或单独的第二模型。
        """
        label_period = self.freqai_info.get("feature_parameters", {}).get(
            "label_period_candles", 48
        )
        # 预测未来 N 根 K 线内的最大上涨空间，作为训练标签而不是 feature。
        future_high = dataframe["high"].rolling(window=label_period).max().shift(-label_period)
        dataframe["&-s_future_return"] = future_high / dataframe["close"] - 1

        return dataframe

    # ============================================================
    # 指标管线（加入 FreqAI 入口）
    # ============================================================

    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        """
        1. 先调用父类计算 NFI 原始指标
        2. 如果启用 FreqAI，再调用 self.freqai.start() 生成 AI 特征和预测
        """
        # NFI 原始指标
        df = super().populate_indicators(df, metadata)

        # FreqAI 特征和预测
        if self.config.get("freqai", {}).get("enabled", False):
            df = self.freqai.start(df, metadata, self)

        return df

    # ============================================================
    # 入场管线（叠加 AI 过滤）
    # ============================================================

    def populate_entry_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        """
        使用父类的入场信号，AI 仅做过滤。
        """
        # 先调用父类获取 NFI 入场信号
        df = super().populate_entry_trend(df, metadata)

        # 如果未启用 FreqAI，直接返回
        if not self.config.get("freqai", {}).get("enabled", False):
            return df

        # AI 入场过滤（LONG）
        df = self._apply_ai_entry_filter(df)

        return df

    def _apply_ai_entry_filter(self, df: DataFrame) -> DataFrame:
        """
        对 NFI 入场信号进行 AI 过滤。

        只过滤 LONG 入场（short 暂不处理）。
        如果 AI 预测未来上涨空间不足，则取消入场。
        """
        long_mask = df["enter_long"] == 1
        if not long_mask.any():
            return df

        for idx in df.index[long_mask]:
            if not self._ai_entry_ok(df, idx):
                pred_return, pred_drawdown = self._get_prediction_values(df.loc[idx])
                df.loc[idx, "enter_long"] = 0
                df.loc[idx, "enter_tag"] = ""
                log.debug(
                    "AI filtered entry: pair=%s bar=%s pred_return=%s pred_drawdown=%s threshold=%.4f",
                    df.loc[idx, "pair"] if "pair" in df.columns else "?",
                    idx,
                    pred_return,
                    pred_drawdown,
                    self._get_ai_threshold(),
                )

        return df

    # ============================================================
    # 坏单提前退出（AI 驱动）
    # ============================================================

    def custom_exit(
        self,
        pair: str,
        trade,
        current_time,
        current_rate: float,
        current_profit: float,
        **kwargs,
    ) -> str | bool:
        """
        自定义退出逻辑。

        Phase 1 顺序：
        1. 硬风控优先，不依赖 AI，不可绕过
        2. AI 坏单退出默认关闭，后续 Phase 3 再启用
        3. 小亏损保护默认关闭，先观察再执行
        4. NFI 原版退出逻辑最后执行
        """
        holding_bars = self._get_holding_bars(trade, current_time)

        # 1. 硬风控：先守住极端亏损和超长死扛
        if self.enable_hard_risk:
            hard_exit = self._hard_risk_exit(pair, holding_bars, current_profit)
            if hard_exit:
                log.info(
                    "Hard risk exit: %s profit=%.4f holding_bars=%s reason=%s",
                    pair,
                    current_profit,
                    holding_bars,
                    hard_exit,
                )
                return hard_exit

        # 2. AI 坏单提前退出：Phase 1 默认关闭，只在显式打开时执行
        if self.enable_ai_bad_exit and self.config.get("freqai", {}).get("enabled", False):
            ai_exit = self._ai_bad_trade_exit(pair, trade, current_time, current_rate, current_profit)
            if ai_exit:
                log.info(f"AI bad trade exit: {pair} profit={current_profit:.4f} reason={ai_exit}")
                return ai_exit

        # 3. 小亏损保护：Phase 1 默认关闭
        loss_exit = self._small_loss_exit(pair, trade, current_time, current_profit)
        if loss_exit:
            log.info(f"Small loss exit: {pair} profit={current_profit:.4f}")
            return loss_exit

        # 4. NFI 原版退出逻辑
        parent_exit = super().custom_exit(
            pair, trade, current_time, current_rate, current_profit, **kwargs
        )
        if parent_exit:
            return parent_exit

        return False

    def _hard_risk_exit(self, pair: str, holding_bars: int, current_profit: float) -> str | bool:
        """
        硬风控：只处理明确的极端风险，不依赖 AI。
        """
        if current_profit <= self.max_drawdown_threshold:
            return "hard_max_drawdown_exit"

        if (
            current_profit <= self.loss_time_profit_1
            and holding_bars >= self.loss_time_exit_bars_1
        ):
            return "hard_time_loss_24h"

        if (
            current_profit <= self.loss_time_profit_2
            and holding_bars >= self.loss_time_exit_bars_2
        ):
            return "hard_time_loss_48h"

        if (
            current_profit < self.stale_profit_threshold
            and holding_bars >= self.stale_time_exit_bars
        ):
            return "hard_stale_trade_exit"

        return False

    def _ai_bad_trade_exit(
        self,
        pair: str,
        trade,
        current_time,
        current_rate: float,
        current_profit: float,
    ) -> str | bool:
        """
        AI 坏单检测：
        - 持仓亏损（current_profit < 0）
        - AI 预测未来市场继续恶化
        - 满足条件时提前退出，避免死扛
        """
        if current_profit >= 0:
            # 盈利单不触发 AI 退出
            return False

        # 获取当前交易对的数据
        df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if df is None or df.empty:
            return False

        # 获取最近一根 K 线
        last_candle = df.iloc[-1]

        do_predict = self._safe_float(last_candle.get("do_predict"), 0)
        if int(do_predict) != 1:
            # 超出训练分布，不做 AI 退出决策
            return False

        pred_return, pred_drawdown = self._get_prediction_values(last_candle)
        if pred_return is None:
            return False

        holding_bars = self._get_holding_bars(trade, current_time)
        if holding_bars < self.ai_exit_min_bars:
            return False

        if pred_drawdown is None:
            # 当前 LightGBMRegressor 单目标版本没有回撤预测。降级逻辑必须更保守：
            # 只在模型认为后续收益空间极低，并且高周期弱势确认时提前退出。
            if pred_return >= self.ai_bad_return_only_max:
                return False
            if self.ai_exit_require_htf_weak and not self._htf_weak_confirm(pair):
                return False
            return "ai_bad_trade_exit_return_only"

        # AI 必须同时认为反弹空间不足、回撤风险较大，并且高周期确认弱势。
        if pred_return >= self.ai_bad_return_max:
            return False
        if pred_drawdown >= self.ai_bad_drawdown_max:
            return False
        if not self._htf_weak_confirm(pair):
            return False

        return "ai_bad_trade_exit"

    def _time_resistance_exit(self, trade, current_time) -> str | bool:
        """
        兼容旧方法名。新的时间风控由 _hard_risk_exit() 统一处理。
        """
        holding_bars = self._get_holding_bars(trade, current_time)
        if holding_bars >= self.time_resistance_5m:
            return "time_resistance"

        return False

    def _small_loss_exit(
        self,
        pair: str,
        trade,
        current_time,
        current_profit: float,
    ) -> str | bool:
        """
        小亏损保护。

        Phase 1 先默认关闭，避免和硬风控 / AI 退出混在一起影响归因。
        """
        if not self.enable_small_loss_exit:
            return False

        # 仅在浮亏超过 1.5% 时考虑小亏损退出
        if current_profit > self.small_loss_exit_threshold * 0.75:
            return False

        # 可以在这里添加更多条件，如市场状态等
        # 目前保守策略：不主动小亏退出，等待父类逻辑

        return False

    def _get_holding_bars(self, trade, current_time=None) -> int:
        """
        计算持仓 K 线数。
        """
        if not trade or not trade.is_open:
            return 0

        timeframe_minutes = self._timeframe_to_minutes(self.timeframe)
        if timeframe_minutes == 0:
            return 0

        open_time = getattr(trade, "open_date_utc", None) or getattr(trade, "open_date", None)
        if open_time is None or current_time is None:
            return 0

        if hasattr(open_time, "tzinfo") and open_time.tzinfo is not None:
            open_time = open_time.replace(tzinfo=None)
        if hasattr(current_time, "tzinfo") and current_time.tzinfo is not None:
            current_time = current_time.replace(tzinfo=None)

        elapsed = (current_time - open_time).total_seconds() / 60
        return max(int(elapsed / timeframe_minutes), 0)

    def _timeframe_to_minutes(self, timeframe: str) -> int:
        """
        将 timeframe 字符串转换为分钟数。
        """
        multipliers = {"m": 1, "h": 60, "d": 1440, "w": 10080}
        if not timeframe:
            return 5
        unit = timeframe[-1].lower()
        value = int(timeframe[:-1]) if timeframe[:-1].isdigit() else 5
        return value * multipliers.get(unit, 1)

    # ============================================================
    # 动态止损（AI + 盈利保护）
    # ============================================================

    def custom_stoploss(
        self,
        pair: str,
        trade,
        current_time,
        current_rate: float,
        current_profit: float,
        **kwargs,
    ) -> float:
        """
        动态止损只做盈利保护。

        最大亏损、时间止损、坏单退出全部放到 custom_exit()。
        """
        # 获取父类止损
        parent_sl = super().custom_stoploss(
            pair, trade, current_time, current_rate, current_profit, **kwargs
        )
        if parent_sl != -0.99 and parent_sl is not None:
            return parent_sl

        if self.enable_profit_protection and current_profit >= self.profit_protection_trigger:
            protected_profit = current_profit * self.profit_promise_ratio
            stoploss_distance = current_profit - protected_profit
            return -max(stoploss_distance, 0.005)

        # 默认返回 -0.99（使用 NFI 原版止损逻辑）
        return -0.99

    def _dynamic_stoploss(
        self,
        pair: str,
        trade,
        current_time,
        current_rate: float,
        current_profit: float,
    ) -> float | None:
        """
        动态止损逻辑：

        - 盈利保护：浮盈时收紧止损到保本或更高
        - 亏损保护：浮亏时适当放宽，避免被扫
        - AI 收紧（可选）：根据 AI 预测收紧止损
        """
        if current_profit >= self.profit_protection_trigger:
            # 有盈利 → 止损收紧到保本 + 部分利润
            # 例如：浮盈 3%，止损设置到 +1%
            protected_profit = current_profit * self.profit_promise_ratio
            stoploss = -(current_profit - protected_profit)
            return max(stoploss, -0.005)  # 最低止损 -0.5%

        return None

    # ============================================================
    # FreqAI 辅助方法
    # ============================================================

    def _pred_return_column(self) -> str:
        """FreqAI 未来收益预测列。"""
        return "&-s_future_return"

    def _pred_drawdown_column(self) -> str:
        """可选的未来回撤预测列。当前单目标模型不会生成该列。"""
        return "&-s_future_drawdown"

    def _safe_float(self, val, default=None):
        """安全转换 float，过滤 None / NaN / 非数值。"""
        try:
            if val is None:
                return default
            if isinstance(val, pd.Series):
                val = val.iloc[0]
            val = float(val)
            if val != val:
                return default
            return val
        except (TypeError, ValueError):
            return default

    def _get_prediction_values(self, row) -> tuple[float | None, float | None]:
        """从 dataframe 行中读取收益和回撤预测。"""
        pred_return = self._safe_float(row.get(self._pred_return_column()))
        pred_drawdown = self._safe_float(row.get(self._pred_drawdown_column()))
        return pred_return, pred_drawdown

    def _get_prediction(self, df: DataFrame, idx) -> float | None:
        """兼容旧日志：返回 future_return 预测。"""
        val = df.loc[idx, self._pred_return_column()]
        return self._safe_float(val)

    def _get_ai_threshold(self) -> float:
        """
        收益预测动态阈值：训练集均值 - 1.0 * 标准差。

        如果无法获取训练数据统计，返回保守默认值。
        """
        dk = getattr(self.freqai, "dk", None)
        if dk is None or dk.data is None:
            return 0.005

        mean = self._safe_float(dk.data.get(self._pred_return_column() + "_mean"), 0.01)
        std = self._safe_float(dk.data.get(self._pred_return_column() + "_std"), 0.02)
        return max(mean - 1.0 * std, 0.0)

    def _is_weak_entry(self, entry_tag: str | None) -> bool:
        if not entry_tag:
            return False

        tag = str(entry_tag).lower()
        weak_keywords = ["weak", "expanded", "loosened", "ai_candidate"]
        return any(k in tag for k in weak_keywords)

    def _ai_entry_ok(self, df: DataFrame, idx) -> bool:
        """
        判断指定索引处的 NFI 入场信号是否通过 AI 过滤。
        """
        row = df.loc[idx]
        entry_tag = row.get("enter_tag", "")
        is_weak = self._is_weak_entry(entry_tag)

        do_predict = self._safe_float(row.get("do_predict"), 0)
        if int(do_predict) != 1:
            # AI 不确定时：强信号放行，弱信号拒绝
            return not is_weak

        pred_return, pred_drawdown = self._get_prediction_values(row)
        if pred_return is None:
            return not is_weak

        if pred_drawdown is None:
            # 单目标模型降级路径：弱信号需要明确正收益预期，强信号只过滤
            # 极低收益预期，避免把 NFI 原本的强入场过度削弱。
            if is_weak:
                return pred_return > self.ai_weak_min_return
            return pred_return >= self.ai_strong_min_return

        if is_weak:
            return pred_return > self.ai_weak_min_return and pred_drawdown > self.ai_weak_min_drawdown

        # 强信号只在明显危险时拦截
        if pred_drawdown < self.ai_strong_bad_drawdown and pred_return < self.ai_strong_bad_return:
            return False

        return True

    def _htf_weak_confirm(self, pair: str) -> bool:
        """
        高周期弱势确认。

        优先读取主 dataframe 中已经 merge 的 4h 列。缺失或异常时返回 False，
        避免 AI 退出误杀。
        """
        try:
            df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
            if df is None or df.empty:
                return False

            last = df.iloc[-1]
            close_4h = self._safe_float(last.get("close_4h"))
            ema_50_4h = self._safe_float(last.get("ema_50_4h"))
            ema_200_4h = self._safe_float(last.get("ema_200_4h"))

            if close_4h is None:
                close_4h = self._safe_float(last.get("close"))

            if close_4h is None:
                return False

            weak_by_ema50 = ema_50_4h is not None and close_4h < ema_50_4h
            weak_by_ema200 = ema_200_4h is not None and close_4h < ema_200_4h
            return weak_by_ema50 or weak_by_ema200
        except Exception:
            return False

    # ============================================================
    # confirm_trade_entry（可选的入场前额外检查）
    # ============================================================

    def confirm_trade_entry(
        self,
        pair: str,
        order_type: str,
        amount: float,
        rate: float,
        time_in_force: str,
        current_time,
        entry_tag: str | None,
        side: str,
        **kwargs,
    ) -> bool:
        """
        入场前确认：

        1. 先调用父类确认逻辑
        2. 可在此添加额外的入场前检查
        """
        parent_ok = super().confirm_trade_entry(
            pair, order_type, amount, rate, time_in_force, current_time, entry_tag, side, **kwargs
        )
        if not parent_ok:
            return False

        # 可选：在此添加入场前额外检查
        # 例如：仓位数量检查、钱包余额检查等

        return True

    # ============================================================
    # 版本
    # ============================================================

    def version(self) -> str:
        return "nfi-ai-wrapper-v0.2.0-hr20-168h"


class NFIAIWrapperStrategyHR12_120h(NFIAIWrapperStrategy):
    """
    Phase 1 hard-risk variant:
    looser max drawdown and 120h stale exit.
    """

    max_drawdown_threshold = -0.12
    loss_time_profit_1 = -0.05
    loss_time_profit_2 = -0.025
    stale_time_exit_bars = 1440

    def version(self) -> str:
        return "nfi-ai-wrapper-hr12-120h"


class NFIAIWrapperStrategyHR15_120h(NFIAIWrapperStrategy):
    """
    Phase 1 hard-risk variant:
    looser max drawdown and 120h stale exit.
    """

    max_drawdown_threshold = -0.15
    loss_time_profit_1 = -0.05
    loss_time_profit_2 = -0.025
    stale_time_exit_bars = 1440

    def version(self) -> str:
        return "nfi-ai-wrapper-hr15-120h"


class NFIAIWrapperStrategyHR12_168h(NFIAIWrapperStrategy):
    """
    Phase 1 hard-risk variant:
    looser max drawdown and 168h stale exit.
    """

    max_drawdown_threshold = -0.12
    loss_time_profit_1 = -0.05
    loss_time_profit_2 = -0.025
    stale_time_exit_bars = 2016

    def version(self) -> str:
        return "nfi-ai-wrapper-hr12-168h"


class NFIAIWrapperStrategyHR15_168h(NFIAIWrapperStrategy):
    """
    Phase 1 hard-risk variant:
    looser max drawdown and 168h stale exit.
    """

    max_drawdown_threshold = -0.15
    loss_time_profit_1 = -0.05
    loss_time_profit_2 = -0.025
    stale_time_exit_bars = 2016

    def version(self) -> str:
        return "nfi-ai-wrapper-hr15-168h"


class NFIAIWrapperStrategyHR20_168h(NFIAIWrapperStrategy):
    """
    Two-year matrix variant:
    looser max drawdown and 168h stale exit.
    """

    max_drawdown_threshold = -0.20
    loss_time_profit_1 = -0.07
    loss_time_profit_2 = -0.04
    stale_time_exit_bars = 2016

    def version(self) -> str:
        return "nfi-ai-wrapper-hr20-168h"


class NFIAIWrapperStrategyHR20_240h(NFIAIWrapperStrategy):
    """
    Two-year matrix variant:
    looser max drawdown and 240h stale exit.
    """

    max_drawdown_threshold = -0.20
    loss_time_profit_1 = -0.07
    loss_time_profit_2 = -0.04
    stale_time_exit_bars = 2880

    def version(self) -> str:
        return "nfi-ai-wrapper-hr20-240h"


class NFIAIWrapperStrategyHR25_240h(NFIAIWrapperStrategy):
    """
    Two-year matrix variant:
    very loose max drawdown and 240h stale exit.
    """

    max_drawdown_threshold = -0.25
    loss_time_profit_1 = -0.08
    loss_time_profit_2 = -0.05
    stale_time_exit_bars = 2880

    def version(self) -> str:
        return "nfi-ai-wrapper-hr25-240h"


class NFIAIWrapperStrategyAIStrict006(NFIAIWrapperStrategy):
    """
    Phase 2 AI-entry matrix variant.
    """

    ai_strong_min_return = 0.006
    ai_weak_min_return = 0.014

    def version(self) -> str:
        return "nfi-ai-wrapper-ai-strict-006"


class NFIAIWrapperStrategyAIStrict010(NFIAIWrapperStrategy):
    """
    Phase 2 AI-entry matrix variant.
    """

    ai_strong_min_return = 0.010
    ai_weak_min_return = 0.018

    def version(self) -> str:
        return "nfi-ai-wrapper-ai-strict-010"


class NFIAIWrapperStrategyAIStrict015(NFIAIWrapperStrategy):
    """
    Phase 2 AI-entry matrix variant.
    """

    ai_strong_min_return = 0.015
    ai_weak_min_return = 0.024

    def version(self) -> str:
        return "nfi-ai-wrapper-ai-strict-015"


class NFIAIWrapperStrategyAIExitReturnOnly(NFIAIWrapperStrategy):
    """
    Phase 3 AI-exit experiment for the current single-target FreqAI model.
    """

    enable_ai_bad_exit = True
    ai_exit_min_bars = 144
    ai_bad_return_only_max = 0.003

    def version(self) -> str:
        return "nfi-ai-wrapper-ai-exit-return-only"


class NFIAIWrapperStrategyAIExitReturnOnly008(NFIAIWrapperStrategy):
    """
    Phase 3 AI-exit experiment with a looser single-target threshold.
    """

    enable_ai_bad_exit = True
    ai_exit_min_bars = 144
    ai_bad_return_only_max = 0.008

    def version(self) -> str:
        return "nfi-ai-wrapper-ai-exit-return-only-008"


class NFIAIWrapperStrategyAIExitReturnOnly015(NFIAIWrapperStrategy):
    """
    Phase 3 AI-exit experiment with an aggressive single-target threshold.
    """

    enable_ai_bad_exit = True
    ai_exit_min_bars = 144
    ai_bad_return_only_max = 0.015

    def version(self) -> str:
        return "nfi-ai-wrapper-ai-exit-return-only-015"


class NFIAIWrapperStrategyAIExitReturnOnly008NoHTF(NFIAIWrapperStrategy):
    """
    Phase 3 diagnostic variant to test whether HTF confirmation is blocking exits.
    """

    enable_ai_bad_exit = True
    ai_exit_min_bars = 144
    ai_bad_return_only_max = 0.008
    ai_exit_require_htf_weak = False

    def version(self) -> str:
        return "nfi-ai-wrapper-ai-exit-return-only-008-no-htf"


class NFIAIWrapperStrategyBadTradeRisk(NFIAIWrapperStrategy):
    """
    Phase 4 single-target bad-trade risk experiment.

    The target is designed for early-exit decisions, not for entry quality:
    high values indicate deep future drawdown with weak recovery potential.
    """

    enable_ai_bad_exit = True
    ai_exit_min_bars = 72
    bad_trade_risk_exit_threshold = 0.035
    bad_trade_risk_entry_threshold = 0.08
    bad_trade_risk_weak_entry_threshold = 0.045

    def set_freqai_targets(self, dataframe: DataFrame, metadata: dict, **kwargs) -> DataFrame:
        label_period = self.freqai_info.get("feature_parameters", {}).get(
            "label_period_candles", 48
        )
        future_high = dataframe["high"].rolling(window=label_period).max().shift(-label_period)
        future_low = dataframe["low"].rolling(window=label_period).min().shift(-label_period)

        future_return = future_high / dataframe["close"] - 1
        future_drawdown = future_low / dataframe["close"] - 1
        failed_recovery = (-future_return).clip(lower=0)
        drawdown_risk = (-future_drawdown).clip(lower=0)

        dataframe["&-s_bad_trade_risk"] = drawdown_risk + 0.5 * failed_recovery
        return dataframe

    def _pred_return_column(self) -> str:
        return "&-s_bad_trade_risk"

    def _get_prediction_values(self, row) -> tuple[float | None, float | None]:
        risk = self._safe_float(row.get(self._pred_return_column()))
        return risk, None

    def _ai_entry_ok(self, df: DataFrame, idx) -> bool:
        row = df.loc[idx]
        entry_tag = row.get("enter_tag", "")
        is_weak = self._is_weak_entry(entry_tag)

        do_predict = self._safe_float(row.get("do_predict"), 0)
        if int(do_predict) != 1:
            return not is_weak

        risk, _ = self._get_prediction_values(row)
        if risk is None:
            return not is_weak

        if is_weak:
            return risk <= self.bad_trade_risk_weak_entry_threshold
        return risk <= self.bad_trade_risk_entry_threshold

    def _ai_bad_trade_exit(
        self,
        pair: str,
        trade,
        current_time,
        current_rate: float,
        current_profit: float,
    ) -> str | bool:
        if current_profit >= 0:
            return False

        df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if df is None or df.empty:
            return False

        last_candle = df.iloc[-1]
        do_predict = self._safe_float(last_candle.get("do_predict"), 0)
        if int(do_predict) != 1:
            return False

        holding_bars = self._get_holding_bars(trade, current_time)
        if holding_bars < self.ai_exit_min_bars:
            return False

        risk, _ = self._get_prediction_values(last_candle)
        if risk is None or risk < self.bad_trade_risk_exit_threshold:
            return False

        return "ai_bad_trade_risk_exit"

    def version(self) -> str:
        return "nfi-ai-wrapper-bad-trade-risk"


class NFIAIWrapperStrategyBadTradeRiskExitOnly(NFIAIWrapperStrategyBadTradeRisk):
    """
    Phase 4 diagnostic: use bad-trade risk for exits only, not entry filtering.
    """

    bad_trade_risk_entry_threshold = 999
    bad_trade_risk_weak_entry_threshold = 999

    def version(self) -> str:
        return "nfi-ai-wrapper-bad-trade-risk-exit-only"
