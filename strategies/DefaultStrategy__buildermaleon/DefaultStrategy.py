from freqtrade.strategy import IStrategy
from pandas import DataFrame
import talib


class DefaultStrategy(IStrategy):
    minimal_roi = {
        "0": 0.03,
        "15": 0.02,
        "30": 0.015,
        "60": 0.01
    }

    stoploss = -0.03
    timeframe = '3m'
    rsi_period = 7
    rsi_buy_threshold = 45
    rsi_sell_threshold = 55

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe['rsi'] = talib.RSI(dataframe['close'], timeperiod=self.rsi_period)
        dataframe['sma_20'] = dataframe['close'].rolling(window=20).mean()
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            ((dataframe['rsi'] < self.rsi_buy_threshold) |
             (dataframe['close'] < dataframe['sma_20'] * 0.98)) &
            (dataframe['volume'] > 0),
            'enter_long'
        ] = 1
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            ((dataframe['rsi'] > self.rsi_sell_threshold) |
             (dataframe['close'] > dataframe['sma_20'] * 1.02)),
            'exit_long'
        ] = 1
        return dataframe
