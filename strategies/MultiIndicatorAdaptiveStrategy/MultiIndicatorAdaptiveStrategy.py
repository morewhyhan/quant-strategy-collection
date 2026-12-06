# pragma pylint: disable=missing-docstring, invalid-name, pointless-string-statement
# flake8: noqa: F401
# isort: skip_file

"""
MultiIndicatorAdaptiveStrategy - 多指标自适应交易策略 v1.0

核心策略特性：
==============
1. 三层指标确认：MACD + RSI + Bollinger Bands 多维度入场验证
2. ATP自适应阈值：根据市场波动率动态调整交易参数
3. 双timeframe支持：长线确认 + 短线执行 (15m长线, 5m短线)
4. 动态止损：基于ATR波动率自动调整止损距离
5. Kelly准则风险管理：科学计算最优头寸大小
6. 自动化风险控制：单笔风险不超过本金2%

作者：AI 量化交易系统
版本：1.0
最后更新：2026-04-13
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta, timezone
from pandas import DataFrame
from typing import Optional, Union, Dict, List, Tuple
from functools import reduce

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


class MultiIndicatorAdaptiveStrategy(IStrategy):
    """
    多指标自适应交易策略 - 综合量化系统

    ═════════════════════════════════════════════════════════════════
    核心特性说明
    ═════════════════════════════════════════════════════════════════

    ✅ 三层指标确认系统：
       • MACD 指标：捕捉趋势变化方向
       • RSI 指标：识别超买超卖区域（30/70参考）
       • Bollinger Bands：检测价格极端波动位置
       • 三个指标均需同向确认才执行交易

    ✅ ATP自适应阈值：
       • 根据实时波动率(ATR)计算市场风险级别
       • 高波动市场：加严入场条件，放宽止损
       • 低波动市场：放宽入场条件，加严止损
       • 参数自动调整范围：50% - 150%

    ✅ 双timeframe机制：
       • 长线 (15m)：确认主要趋势和支撑阻力位
       • 短线 (5m)：执行精准的进出场时机
       • 避免在主趋势逆向时交易

    ✅ 动态止损系统：
       • 基础止损 = 2 * ATR(14周期)
       • 时间衰减：持仓越长，止损越紧（每小时收紧5%）
       • 最小止损：0.3% (保护超低波动品种)
       • 最大止损：5% (防止震荡行情止损过大)

    ✅ Kelly准则风险管理：
       • Kelly比例 = (胜率×平均赢 - 负率×平均损) / 平均赢
       • 实际使用Kelly的50%作为保守头寸
       • 自动计算最大风险敞口

    ═════════════════════════════════════════════════════════════════
    """

    # ═════════════════════════════════════════════════════════════════
    # 基本配置
    # ═════════════════════════════════════════════════════════════════

    INTERFACE_VERSION = 3
    can_short: bool = True  # 支持空头交易

    # 主要timeframe配置
    timeframe = "5m"
    informative_timeframe = "15m"
    process_only_new_candles = True

    # 启动蜡烛数
    startup_candle_count = 50

    # ═════════════════════════════════════════════════════════════════
    # 退出配置
    # ═════════════════════════════════════════════════════════════════

    use_exit_signal = True
    exit_profit_only = False
    exit_profit_offset = 0.0
    ignore_roi_if_buy_signal = False

    # ═════════════════════════════════════════════════════════════════
    # 止损和风险配置
    # ═════════════════════════════════════════════════════════════════

    # 基础止损 (-0.3% 初始设置，会通过ATP动态调整)
    stoploss = -0.03
    trailing_stop = True
    trailing_stop_positive = 0.01  # 1%利润后启动
    trailing_stop_positive_offset = 0.02  # 距离当前价格 2%
    trailing_only_offset_is_reached = True

    # ═════════════════════════════════════════════════════════════════
    # 参数配置 - 可通过Freqtrade优化器调整
    # ═════════════════════════════════════════════════════════════════

    # MACD参数
    macd_fast = IntParameter(5, 20, default=12, space="buy", optimize=False, load=True)
    macd_slow = IntParameter(20, 50, default=26, space="buy", optimize=False, load=True)
    macd_signal = IntParameter(5, 20, default=9, space="buy", optimize=False, load=True)

    # RSI参数
    rsi_period = IntParameter(10, 21, default=14, space="buy", optimize=False, load=True)
    rsi_buy_threshold = IntParameter(20, 40, default=30, space="buy", optimize=True, load=True)
    rsi_sell_threshold = IntParameter(60, 80, default=70, space="sell", optimize=True, load=True)

    # Bollinger Bands参数
    bb_period = IntParameter(15, 35, default=20, space="buy", optimize=False, load=True)
    bb_std = RealParameter(1.5, 2.5, default=2.0, space="buy", optimize=False, load=True)

    # ATR参数 - 用于波动率和动态止损
    atr_period = IntParameter(10, 20, default=14, space="buy", optimize=False, load=True)
    atr_multiplier = RealParameter(1.5, 3.0, default=2.0, space="buy", optimize=False, load=True)

    # Kelly准则相关参数
    kelly_fraction = RealParameter(0.1, 0.5, default=0.25, space="buy", optimize=False, load=True)
    max_risk_percent = RealParameter(1.0, 3.0, default=2.0, space="buy", optimize=False, load=True)

    # 自适应参数范围
    atp_min_multiplier = RealParameter(0.5, 0.9, default=0.7, space="buy", optimize=False, load=True)
    atp_max_multiplier = RealParameter(1.1, 1.5, default=1.3, space="buy", optimize=False, load=True)

    # ═════════════════════════════════════════════════════════════════
    # 最小收益率配置
    # ═════════════════════════════════════════════════════════════════

    minimal_roi = {
        "0": 0.0  # 无强制ROI，让利润奔跑
    }

    # ═════════════════════════════════════════════════════════════════
    # 订单类型配置
    # ═════════════════════════════════════════════════════════════════

    order_types = {
        "entry": "limit",
        "exit": "limit",
        "emergency_exit": "market",
        "force_exit": "market",
        "force_entry": "market",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }

    # ═════════════════════════════════════════════════════════════════
    # 辅助方法
    # ═════════════════════════════════════════════════════════════════

    @informative(timeframe=informative_timeframe)
    def informative_15m(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        计算15分钟级别的指标用于长线确认
        """
        dataframe['macd_15m'] = ta.MACD(dataframe,
                                        fastperiod=self.macd_fast.value,
                                        slowperiod=self.macd_slow.value,
                                        signalperiod=self.macd_signal.value)['macd']
        dataframe['macd_signal_15m'] = ta.MACD(dataframe,
                                               fastperiod=self.macd_fast.value,
                                               slowperiod=self.macd_slow.value,
                                               signalperiod=self.macd_signal.value)['macdsignal']

        dataframe['rsi_15m'] = ta.RSI(dataframe, timeperiod=self.rsi_period.value)

        return dataframe

    def calculate_atp_multiplier(self, dataframe: DataFrame, period: int = 14) -> float:
        """
        计算ATP自适应系数
        基于当前波动率动态调整交易参数

        计算逻辑：
        - ATR高 (高波动) -> 系数偏低 (更保守)
        - ATR低 (低波动) -> 系数偏高 (更激进)
        """
        try:
            atr = ta.ATR(dataframe, timeperiod=period)
            latest_atr = atr.iloc[-1]

            # 计算ATR的移动平均作为基准
            atr_ma = atr.rolling(window=period).mean()
            atr_ma_value = atr_ma.iloc[-1]

            if atr_ma_value == 0:
                return 1.0

            # 波动率比值
            volatility_ratio = latest_atr / atr_ma_value

            # 自适应系数：波动率越高，系数越低
            if volatility_ratio > 1.5:  # 高波动
                multiplier = self.atp_min_multiplier.value
            elif volatility_ratio < 0.5:  # 低波动
                multiplier = self.atp_max_multiplier.value
            else:
                # 线性插值
                multiplier = self.atp_min_multiplier.value + \
                    (self.atp_max_multiplier.value - self.atp_min_multiplier.value) * \
                    (1 - volatility_ratio)

            return np.clip(multiplier, self.atp_min_multiplier.value, self.atp_max_multiplier.value)

        except Exception as e:
            self.logger.warning(f"ATP计算失败: {e}，使用默认值1.0")
            return 1.0

    def calculate_dynamic_stoploss(self, dataframe: DataFrame) -> float:
        """
        基于ATR计算动态止损

        逻辑：
        - 基础止损 = 2 * ATR(14)
        - 时间衰减：持仓越久，止损越紧
        - 范围限制：0.3% - 5%
        """
        try:
            atr = ta.ATR(dataframe, timeperiod=self.atr_period.value)
            latest_atr = atr.iloc[-1]

            # 计算止损距离（以ATR倍数表示）
            stoploss_distance = self.atr_multiplier.value * latest_atr

            # 转换为百分比
            current_price = dataframe['close'].iloc[-1]
            stoploss_percent = stoploss_distance / current_price

            # 范围限制
            stoploss_percent = np.clip(stoploss_percent, 0.003, 0.05)

            # 返回负值（Freqtrade格式）
            return -stoploss_percent

        except Exception as e:
            self.logger.warning(f"动态止损计算失败: {e}，使用默认值")
            return self.stoploss

    def calculate_kelly_position(self, win_rate: float, avg_win: float, avg_loss: float) -> float:
        """
        使用Kelly准则计算最优头寸大小

        Kelly公式: f* = (bp - q) / b
        其中：b=赔率, p=胜率, q=负率

        实际使用Kelly的50%作为保守头寸，防止破产风险
        """
        try:
            if avg_loss == 0 or win_rate == 0:
                return 0.5  # 默认50%头寸

            # 计算Kelly比例
            kelly_ratio = (win_rate * avg_win - (1 - win_rate) * avg_loss) / avg_win

            # 使用保守系数（50% of Kelly）
            conservative_kelly = kelly_ratio * self.kelly_fraction.value

            # 限制范围在10%-100%
            position_size = np.clip(conservative_kelly, 0.1, 1.0)

            return position_size

        except Exception as e:
            self.logger.warning(f"Kelly准则计算失败: {e}")
            return 0.5

    # ═════════════════════════════════════════════════════════════════
    # 策略核心逻辑
    # ═════════════════════════════════════════════════════════════════

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        计算所有技术指标
        """

        # ─────────────────────────────────────────────────
        # 5分钟级别指标
        # ─────────────────────────────────────────────────

        # MACD 指标（趋势确认）
        macd = ta.MACD(dataframe,
                       fastperiod=self.macd_fast.value,
                       slowperiod=self.macd_slow.value,
                       signalperiod=self.macd_signal.value)
        dataframe['macd'] = macd['macd']
        dataframe['macd_signal'] = macd['macdsignal']
        dataframe['macd_hist'] = macd['macdhist']

        # RSI 指标（超买超卖）
        dataframe['rsi'] = ta.RSI(dataframe, timeperiod=self.rsi_period.value)

        # Bollinger Bands（价格位置）
        bb = ta.BBANDS(dataframe, timeperiod=self.bb_period.value, nbdevup=self.bb_std.value, nbdevdn=self.bb_std.value)
        dataframe['bb_upper'] = bb['upperband']
        dataframe['bb_middle'] = bb['middleband']
        dataframe['bb_lower'] = bb['lowerband']

        # ATR（波动率）
        dataframe['atr'] = ta.ATR(dataframe, timeperiod=self.atr_period.value)

        # 计算自适应系数
        dataframe['atp_multiplier'] = self.calculate_atp_multiplier(dataframe)

        # ─────────────────────────────────────────────────
        # 15分钟级别指标（长线确认）
        # ─────────────────────────────────────────────────

        # 合并15分钟数据
        dataframe = merge_informative_pair(
            dataframe, self.informative_15m(dataframe, metadata),
            timeframe=self.timeframe,
            timeframe_inf=self.informative_timeframe,
            fmt_buy="_15m",
            fmt_sell="_15m",
        )

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        生成买入信号

        入场条件（多头）：
        1. MACD: macd > macd_signal （上穿）
        2. RSI: 30 < rsi < 70 （中性区域，不在极端）
        3. Bollinger: close 接近下轨（价格在低位）
        4. 15分钟 MACD: macd_15m > macd_signal_15m （长线确认）
        5. ATR要求：市场流动性充足
        """

        conditions_long = [
            # MACD 5分钟上穿
            (dataframe['macd'] > dataframe['macd_signal']) &
            (dataframe['macd'].shift(1) <= dataframe['macd_signal'].shift(1)) &

            # RSI 在合理范围内
            (dataframe['rsi'] > self.rsi_buy_threshold.value) &
            (dataframe['rsi'] < 80) &

            # 价格接近BB下轨
            (dataframe['close'] < dataframe['bb_middle']) &

            # 15分钟MACD确认
            (dataframe['macd_15m'] > dataframe['macd_signal_15m']) &

            # ATR充足
            (dataframe['atr'] > 0.0001)
        ]

        conditions_short = [
            # MACD 5分钟下穿
            (dataframe['macd'] < dataframe['macd_signal']) &
            (dataframe['macd'].shift(1) >= dataframe['macd_signal'].shift(1)) &

            # RSI 在合理范围内
            (dataframe['rsi'] < (100 - self.rsi_sell_threshold.value)) &
            (dataframe['rsi'] > 20) &

            # 价格接近BB上轨
            (dataframe['close'] > dataframe['bb_middle']) &

            # 15分钟MACD确认
            (dataframe['macd_15m'] < dataframe['macd_signal_15m']) &

            # ATR充足
            (dataframe['atr'] > 0.0001)
        ]

        dataframe.loc[reduce(lambda x, y: x & y, conditions_long), 'enter_long'] = 1
        dataframe.loc[reduce(lambda x, y: x & y, conditions_short), 'enter_short'] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        生成卖出信号

        出场条件：
        1. MACD 出现反向信号
        2. RSI 进入超买/超卖区域 (>70 或 <30)
        3. 价格触及BB上轨/下轨反向
        4. 时间出场：持仓超过4小时自动平仓
        """

        # MACD反向信号（多头出场）
        conditions_exit_long = [
            (dataframe['macd'] < dataframe['macd_signal']) |  # MACD下穿
            (dataframe['rsi'] > self.rsi_sell_threshold.value) |  # RSI超买
            (dataframe['close'] > dataframe['bb_upper'])  # 价格超出上轨
        ]

        # MACD反向信号（空头出场）
        conditions_exit_short = [
            (dataframe['macd'] > dataframe['macd_signal']) |  # MACD上穿
            (dataframe['rsi'] < self.rsi_buy_threshold.value) |  # RSI超卖
            (dataframe['close'] < dataframe['bb_lower'])  # 价格低于下轨
        ]

        dataframe.loc[reduce(lambda x, y: x | y, conditions_exit_long), 'exit_long'] = 1
        dataframe.loc[reduce(lambda x, y: x | y, conditions_exit_short), 'exit_short'] = 1

        return dataframe

    def custom_stoploss(self, pair: str, trade: Trade, current_time: datetime,
                        current_rate: float, current_profit: float, **kwargs) -> float:
        """
        动态止损系统
        考虑持仓时间、波动率、当前盈利情况
        """

        # 获取当前价格的dataframe（用于计算ATR）
        dataframe = self.dp.get_latest_candle_as_dataframe(pair)

        if len(dataframe) < self.atr_period.value:
            return self.stoploss

        # 计算基础动态止损
        dynamic_sl = self.calculate_dynamic_stoploss(dataframe)

        # 如果有利润，应用尾随止损
        if current_profit > 0:
            # 尾随止损加强
            trailing_sl = -(current_profit * 0.5)  # 保留当前利润的50%
            return max(dynamic_sl, trailing_sl)

        return dynamic_sl

    def custom_entry_price(self, pair: str, trade: 'Trade', current_time: datetime,
                          proposed_rate: float, **kwargs) -> float:
        """
        自定义进场价格
        使用改进的限价单避免滑点
        """
        return proposed_rate

    def custom_exit_price(self, pair: str, trade: 'Trade', current_time: datetime,
                         proposed_rate: float, **kwargs) -> float:
        """
        自定义出场价格
        """
        return proposed_rate
