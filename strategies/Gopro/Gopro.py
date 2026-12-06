# pragma pylint: disable=missing-docstring, invalid-name, pointless-string-statement
# flake8: noqa: F401

# --- Do not remove these libs ---
import numpy as np  # noqa
import pandas as pd  # noqa
from pandas import DataFrame

# --------------------------------
# Add your lib to import here
import talib.abstract as ta
import qtpylib


class Gopro:
    INTERFACE_VERSION = 2
    minimal_roi = {
        "0": 0.01,
    }
    stoploss = -0.02
    trailing_stop = False
    timeframe = '5m'
    process_only_new_candles = False
    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False
    startup_candle_count: int = 200

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe['ema5'] = ta.EMA(dataframe, timeperiod=5)
        dataframe['ema21'] = ta.EMA(dataframe, timeperiod=21)
        dataframe['ema50'] = ta.EMA(dataframe, timeperiod=50)
        dataframe['ema200'] = ta.EMA(dataframe, timeperiod=200)
        bb = ta.BBANDS(dataframe, timeperiod=20, nbdevup=2.0, nbdevdn=2.0)
        dataframe['%B'] = (dataframe['close'] - bb['lowerband']) / (bb['upperband'] - bb['lowerband'])
        dataframe['ao'] = qtpylib.awesome_oscillator(dataframe)
        dataframe['adx'] = ta.ADX(dataframe, timeperiod=14)
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (
                (dataframe['ema5'] > dataframe['ema21'])
                &
                (dataframe['ema50'] > dataframe['ema200'])
                &
                (dataframe['%B'] > 0.0075)
                &
                (dataframe['adx'] > 15)
                &
                (dataframe['ao'] > 0)
                &
                (dataframe['ao'] > dataframe['ao'].shift())
                &
                (dataframe['volume'] > 0)
            ),
            'enter_long'] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (
                (dataframe['volume'] > 0)
            ),
            'exit_long'] = 0
        return dataframe
