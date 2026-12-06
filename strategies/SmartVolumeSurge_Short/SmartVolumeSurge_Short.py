import talib
from freqtrade.strategy import IStrategy, merge_informative_pair
from freqtrade.persistence import Trade
from pandas import DataFrame
import pandas_ta as ta
from datetime import datetime, timedelta
import logging

log = logging.getLogger(__name__)


class SmartVolumeSurge_Short(IStrategy):
    """
    智能成交量激增策略 - 做空版本
    SmartVolumeSurge Short Strategy

    此策略专门用于检测下跌趋势并进行卖空操作
    This strategy detects downtrends and executes short positions
    """

    INTERFACE_VERSION = 3

    # 参数配置 (Parameters Configuration)
    minimal_roi = {
        "0": 0.10  # 目标收益率 10% (Target profit: 10%)
    }

    stoploss = -0.10  # 止损 10% (Stop loss: 10%)
    trailing_stop = True
    trailing_stop_positive = 0.01
    trailing_stop_positive_offset = 0.02
    trailing_only_offset_is_reached = True

    # 适应性时间框架 (Adaptive timeframe)
    timeframe = '5m'

    # 运行频率 (Run frequency)
    process_only_new_candles = True

    # 优化参数 - 做空版本 (Optimizable Parameters - Short Version)
    volume_surge_short = 2.0  # 做空时成交量倍数 (Short volume multiplier)
    rsi_entry_short = 65  # RSI 入场阈值（做空时应高于65）(RSI entry: >65)
    rsi_exit_short = 35  # RSI 退出阈值（做空时低于35平仓）(RSI exit: <35)
    atr_multiple_short = 2.0  # ATR 倍数 (ATR multiplier)
    volume_decline_threshold = 0.5  # 成交量下降到原来的 50% 就认为衰弱 (Volume decline for short exit)

    # 可优化参数 (Optimizable)
    vol_surge_short = 2.0  # 成交量突增倍数
    rsi_short_entry = 65
    rsi_short_exit = 35

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        计算技术指标 (Calculate Technical Indicators)
        """

        # RSI 指标 (RSI Indicator)
        dataframe['rsi'] = talib.RSI(dataframe['close'], timeperiod=14)

        # 移动平均线 (Moving Averages)
        dataframe['ma20'] = talib.SMA(dataframe['close'], timeperiod=20)
        dataframe['ma50'] = talib.SMA(dataframe['close'], timeperiod=50)

        # MACD 指标 (MACD Indicator)
        macd, signal, hist = talib.MACD(dataframe['close'], fastperiod=12, slowperiod=26, signalperiod=9)
        dataframe['macd'] = macd
        dataframe['macd_signal'] = signal
        dataframe['macd_hist'] = hist

        # ATR 指标 (ATR Indicator)
        dataframe['atr'] = talib.ATR(dataframe['high'], dataframe['low'], dataframe['close'], timeperiod=14)

        # ADX 指标 - 判断趋势强度 (ADX - Trend Strength)
        dataframe['adx'] = talib.ADX(dataframe['high'], dataframe['low'], dataframe['close'], timeperiod=14)

        # 成交量移动平均 (Volume Moving Average)
        dataframe['volume_avg_20'] = dataframe['volume'].rolling(20).mean()

        # 布林通道 (Bollinger Bands)
        bb_avg = talib.SMA(dataframe['close'], timeperiod=20)
        bb_upper = bb_avg + (talib.STDDEV(dataframe['close'], timeperiod=20) * 2)
        bb_lower = bb_avg - (talib.STDDEV(dataframe['close'], timeperiod=20) * 2)
        dataframe['bb_upper'] = bb_upper
        dataframe['bb_lower'] = bb_lower
        dataframe['bb_middle'] = bb_avg

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        生成入场信号 - 做空 (Generate Entry Signals - Short)
        入场条件：检测下跌趋势并卖空
        Entry condition: Detect downtrend and short
        """

        dataframe.loc[:, 'enter_short'] = 0

        # 做空的条件 (Short entry conditions):
        # 1. 成交量突降（成交量下降到平均值以下）(Volume decline below average)
        # 2. RSI > 65（市场超买，可能反转下跌）(RSI > 65: overbought, likely to reverse)
        # 3. 价格在布林通道上方（高位，风险大）(Price at BB upper: high risk)
        # 4. 短期均线在长期均线下方（下跌趋势）(MA20 < MA50: downtrend)
        # 5. MACD 信号向下（下跌动力）(MACD histogram negative: downtrend momentum)
        # 6. ADX > 20（趋势明确）(ADX > 20: clear trend)

        condition_volume_decline = dataframe['volume'] < (dataframe['volume_avg_20'] * self.volume_decline_threshold)
        condition_rsi_high = dataframe['rsi'] > self.rsi_short_entry
        condition_bb_top = dataframe['close'] > dataframe['bb_upper'] * 0.98  # 接近上方
        condition_ma_bearish = dataframe['ma20'] < dataframe['ma50']
        condition_macd_neg = dataframe['macd'] < dataframe['macd_signal']
        condition_adx = dataframe['adx'] > 20
        condition_liquidity = dataframe['volume'] > dataframe['volume_avg_20'] * 0.5

        # 组合所有条件 (Combine all conditions)
        dataframe.loc[
            (condition_volume_decline) &
            (condition_rsi_high) &
            (condition_bb_top) &
            (condition_ma_bearish) &
            (condition_macd_neg) &
            (condition_adx) &
            (condition_liquidity),
            'enter_short'
        ] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        生成退出信号 - 做空平仓 (Generate Exit Signals - Short Close)
        """

        dataframe.loc[:, 'exit_short'] = 0

        # 做空平仓条件 (Short exit conditions):
        # 1. RSI < 35（市场超卖，反弹风险）(RSI < 35: oversold, bounce risk)
        # 2. 价格跌破下布林（强势下跌已完成）(Price below BB lower: downtrend complete)
        # 3. MACD 信号向上（下跌动力衰竭）(MACD histogram positive: momentum reversal)
        # 4. 价格上升穿过短期均线（趋势反转）(Price > MA20: trend reversal)
        # 5. 时间止盈（持仓超过8小时）(Time-based: >8 hours held)

        condition_rsi_low = dataframe['rsi'] < self.rsi_short_exit
        condition_bb_lower = dataframe['close'] < dataframe['bb_lower']
        condition_macd_pos = dataframe['macd'] > dataframe['macd_signal']
        condition_ma_bullish = dataframe['close'] > dataframe['ma20']

        # 组合条件 (Combine conditions)
        dataframe.loc[
            (condition_rsi_low) |
            (condition_bb_lower & condition_macd_pos) |
            (condition_ma_bullish & condition_macd_pos),
            'exit_short'
        ] = 1

        return dataframe

    def custom_stoploss(self, pair: str, trade: Trade, current_time: datetime,
                        current_rate: float, current_profit: float, **kwargs) -> float:
        """
        自定义止损逻辑 (Custom Stoploss Logic)
        """
        # 基础止损
        sl_new = 1 - (1 - self.stoploss)

        # 如果已经获利，逐步抬高止损
        if current_profit > 0.02:  # 如果利润 > 2%
            sl_new = max(sl_new, 1 - 0.02)  # 至少保护 2% 的利润

        if current_profit > 0.05:  # 如果利润 > 5%
            sl_new = max(sl_new, 1 - 0.01)  # 至少保护 1% 的利润

        return sl_new

    def leverage(self, pair: str, info: dict, side: str,
                 leverage_mode: str, leverage: float, reduce_only: bool,
                 position: float, **kwargs) -> float:
        """
        配置杠杆倍数 (Configure Leverage)
        做空时使用 2 倍杠杆（需在期货账户下使用）
        """
        return 1.0  # 保守起见，先用 1 倍（无杠杆）

    def bot_loop_start(self, **kwargs) -> None:
        """
        机器人循环开始 (Bot Loop Start)
        """
        pass
