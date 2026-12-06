import logging
from functools import reduce

import talib.abstract as ta
from pandas import DataFrame
from technical import qtpylib

from freqtrade.strategy import IStrategy


logger = logging.getLogger(__name__)


class FreqaiExampleStrategy(IStrategy):
    """
    面向学习的 FreqAI 示例策略。

    阅读这份策略时，可以按下面这条链路理解：
    1. feature_engineering_*() 定义模型输入特征
    2. set_freqai_targets() 定义模型要学习的目标
    3. populate_indicators() 调用 self.freqai.start() 触发训练/预测
    4. populate_entry_trend() / populate_exit_trend() 使用预测结果交易

    这仍然是教学策略，不适合直接用于实盘。
    """

    minimal_roi = {"0": 0.1, "240": -1}
    stoploss = -0.05
    process_only_new_candles = True
    use_exit_signal = True
    startup_candle_count: int = 40
    can_short = True

    plot_config = {
        "main_plot": {},
        "subplots": {
            "&-s_close": {"&-s_close": {"color": "blue"}},
            "do_predict": {"do_predict": {"color": "brown"}},
        },
    }

    def feature_engineering_expand_all(
        self, dataframe: DataFrame, period: int, metadata: dict, **kwargs
    ) -> DataFrame:
        """
        这里放“会被自动展开”的特征。

        由于 config.json 里配置了：
        - include_timeframes
        - include_shifted_candles
        - include_corr_pairlist
        - indicator_periods_candles

        所以这里定义 1 个特征，FreqAI 最终会自动扩成很多列。

        约定：
        - 作为模型输入的列名必须以 `%` 开头
        """

        # 动量与趋势类特征
        dataframe["%-rsi-period"] = ta.RSI(dataframe, timeperiod=period)
        dataframe["%-mfi-period"] = ta.MFI(dataframe, timeperiod=period)
        dataframe["%-adx-period"] = ta.ADX(dataframe, timeperiod=period)
        dataframe["%-sma-period"] = ta.SMA(dataframe, timeperiod=period)
        dataframe["%-ema-period"] = ta.EMA(dataframe, timeperiod=period)

        # 波动率与价格位置类特征
        bollinger = qtpylib.bollinger_bands(
            qtpylib.typical_price(dataframe), window=period, stds=2.2
        )
        dataframe["bb_lowerband-period"] = bollinger["lower"]
        dataframe["bb_middleband-period"] = bollinger["mid"]
        dataframe["bb_upperband-period"] = bollinger["upper"]

        dataframe["%-bb_width-period"] = (
            dataframe["bb_upperband-period"] - dataframe["bb_lowerband-period"]
        ) / dataframe["bb_middleband-period"]
        dataframe["%-close-bb_lower-period"] = (
            dataframe["close"] / dataframe["bb_lowerband-period"]
        )

        # 价格变化速度
        dataframe["%-roc-period"] = ta.ROC(dataframe, timeperiod=period)

        # 相对成交量，帮助模型理解当前量能是否异常
        dataframe["%-relative_volume-period"] = (
            dataframe["volume"] / dataframe["volume"].rolling(period).mean()
        )

        return dataframe

    def feature_engineering_expand_basic(
        self, dataframe: DataFrame, metadata: dict, **kwargs
    ) -> DataFrame:
        """
        这里放基础特征。

        它们也会按 timeframe / shifted candles / corr pairs 自动展开，
        但不会按 indicator_periods_candles 重复展开。
        """

        dataframe["%-pct-change"] = dataframe["close"].pct_change()
        dataframe["%-raw_volume"] = dataframe["volume"]
        dataframe["%-raw_price"] = dataframe["close"]
        return dataframe

    def feature_engineering_standard(
        self, dataframe: DataFrame, metadata: dict, **kwargs
    ) -> DataFrame:
        """
        这里放不希望被自动大量复制的特征。

        常见用途：
        - 时间特征
        - 自定义统计特征
        - 只想保留 1 份的特征
        """

        dataframe["%-day_of_week"] = dataframe["date"].dt.dayofweek
        dataframe["%-hour_of_day"] = dataframe["date"].dt.hour
        return dataframe

    def set_freqai_targets(self, dataframe: DataFrame, metadata: dict, **kwargs) -> DataFrame:
        """
        定义模型训练目标。

        约定：
        - 目标列必须以 `&` 开头

        当前策略训练的是一个“回归模型”：
        - 让模型预测未来 label_period_candles 根 K 线后的平均收益

        如果你后面想改成分类模型，可以把目标改成 up/down 这类类别标签。
        """

        label_period = self.freqai_info["feature_parameters"]["label_period_candles"]

        dataframe["&-s_close"] = (
            dataframe["close"].shift(-label_period).rolling(label_period).mean()
            / dataframe["close"]
            - 1
        )

        return dataframe

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Bot 接入 FreqAI 的核心入口。

        self.freqai.start(...) 会：
        - 调用上面的特征函数
        - 调用 set_freqai_targets()
        - 根据配置训练 / 加载模型
        - 生成预测结果并回填到 dataframe

        回填后常见可用列包括：
        - do_predict: 当前样本是否允许模型预测
        - &-s_close: 模型预测值
        """

        dataframe = self.freqai.start(dataframe, metadata, self)
        return dataframe

    def populate_entry_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        """
        使用模型输出生成入场信号。

        这里的逻辑很直白：
        - do_predict == 1 时，说明这条数据适合预测
        - &-s_close > 0.01 时，认为未来上涨超过 1%，开多
        - &-s_close < -0.01 时，认为未来下跌超过 1%，开空
        """

        enter_long_conditions = [
            df["do_predict"] == 1,
            df["&-s_close"] > 0.01,
        ]
        if enter_long_conditions:
            df.loc[
                reduce(lambda x, y: x & y, enter_long_conditions),
                ["enter_long", "enter_tag"],
            ] = (1, "long")

        enter_short_conditions = [
            df["do_predict"] == 1,
            df["&-s_close"] < -0.01,
        ]
        if enter_short_conditions:
            df.loc[
                reduce(lambda x, y: x & y, enter_short_conditions),
                ["enter_short", "enter_tag"],
            ] = (1, "short")

        return df

    def populate_exit_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        """
        退出逻辑也依赖预测值方向变化。

        - 多单：当模型不再看涨，而是预测 <= 0，就退出
        - 空单：当模型不再看跌，而是预测 >= 0，就退出
        """

        exit_long_conditions = [df["do_predict"] == 1, df["&-s_close"] < 0]
        if exit_long_conditions:
            df.loc[reduce(lambda x, y: x & y, exit_long_conditions), "exit_long"] = 1

        exit_short_conditions = [df["do_predict"] == 1, df["&-s_close"] > 0]
        if exit_short_conditions:
            df.loc[reduce(lambda x, y: x & y, exit_short_conditions), "exit_short"] = 1

        return df

    def confirm_trade_entry(
        self,
        pair: str,
        order_type: str,
        amount: float,
        rate: float,
        time_in_force: str,
        current_time,
        entry_tag,
        side: str,
        **kwargs,
    ) -> bool:
        """
        下单前再做一次价格保护。

        这里不是 AI 本身的一部分，而是普通策略层的风控：
        - 做多时，如果下单价比最新 close 高太多，就放弃追价
        - 做空时，如果下单价比最新 close 低太多，也放弃
        """

        df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        last_candle = df.iloc[-1].squeeze()

        if side == "long":
            if rate > (last_candle["close"] * (1 + 0.0025)):
                return False
        else:
            if rate < (last_candle["close"] * (1 - 0.0025)):
                return False

        return True
