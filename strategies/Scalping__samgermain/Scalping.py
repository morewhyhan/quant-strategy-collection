
from pandas import DataFrame
import talib.abstract as ta
import qtpylib
from typing import Optional, Union
from datetime import datetime
import pandas as pd
import ccxt


def timeframe_to_minutes(timeframe: str) -> int:
    """
    Same as timeframe_to_seconds, but returns minutes.
    """
    return ccxt.Exchange.parse_timeframe(timeframe) // 60

def merge_informative_pair(
    dataframe: pd.DataFrame,
    informative: pd.DataFrame,
    timeframe: str,
    timeframe_inf: str,
    ffill: bool = True,
    append_timeframe: bool = True,
    date_column: str = "date",
    suffix: str | None = None,
) -> pd.DataFrame:
    """
    Correctly merge informative samples to the original dataframe, avoiding lookahead bias.

    Since dates are candle open dates, merging a 15m candle that starts at 15:00, and a
    1h candle that starts at 15:00 will result in all candles to know the close at 16:00
    which they should not know.

    Moves the date of the informative pair by 1 time interval forward.
    This way, the 14:00 1h candle is merged to 15:00 15m candle, since the 14:00 1h candle is the
    last candle that's closed at 15:00, 15:15, 15:30 or 15:45.

    Assuming inf_tf = '1d' - then the resulting columns will be:
    date_1d, open_1d, high_1d, low_1d, close_1d, rsi_1d

    :param dataframe: Original dataframe
    :param informative: Informative pair, most likely loaded via dp.get_pair_dataframe
    :param timeframe: Timeframe of the original pair sample.
    :param timeframe_inf: Timeframe of the informative pair sample.
    :param ffill: Forwardfill missing values - optional but usually required
    :param append_timeframe: Rename columns by appending timeframe.
    :param date_column: A custom date column name.
    :param suffix: A string suffix to add at the end of the informative columns. If specified,
                   append_timeframe must be false.
    :return: Merged dataframe
    :raise: ValueError if the secondary timeframe is shorter than the dataframe timeframe
    """
    informative = informative.copy()
    minutes_inf = timeframe_to_minutes(timeframe_inf)
    minutes = timeframe_to_minutes(timeframe)
    if minutes == minutes_inf:
        # No need to forwardshift if the timeframes are identical
        informative["date_merge"] = informative[date_column]
    elif minutes < minutes_inf:
        # Subtract "small" timeframe so merging is not delayed by 1 small candle
        # Detailed explanation in https://github.com/freqtrade/freqtrade/issues/4073
        if not informative.empty:
            if timeframe_inf == "1M":
                informative["date_merge"] = (
                    informative[date_column] + pd.offsets.MonthBegin(1)
                ) - pd.to_timedelta(minutes, "m")
            else:
                informative["date_merge"] = (
                    informative[date_column]
                    + pd.to_timedelta(minutes_inf, "m")
                    - pd.to_timedelta(minutes, "m")
                )
        else:
            informative["date_merge"] = informative[date_column]
    else:
        raise ValueError(
            "Tried to merge a faster timeframe to a slower timeframe."
            "This would create new rows, and can throw off your regular indicators."
        )

    # Rename columns to be unique
    date_merge = "date_merge"
    if suffix and append_timeframe:
        raise ValueError("You can not specify `append_timeframe` as True and a `suffix`.")
    elif append_timeframe:
        date_merge = f"date_merge_{timeframe_inf}"
        informative.columns = [f"{col}_{timeframe_inf}" for col in informative.columns]

    elif suffix:
        date_merge = f"date_merge_{suffix}"
        informative.columns = [f"{col}_{suffix}" for col in informative.columns]

    # Combine the 2 dataframes
    # all indicators on the informative sample MUST be calculated before this point
    if ffill:
        # https://pandas.pydata.org/docs/user_guide/merging.html#timeseries-friendly-merging
        # merge_ordered - ffill method is 2.5x faster than separate ffill()
        dataframe = pd.merge_ordered(
            dataframe,
            informative,
            fill_method="ffill",
            left_on="date",
            right_on=date_merge,
            how="left",
        )

        if len(dataframe) > 1 and len(informative) > 0 and pd.isnull(dataframe.at[0, date_merge]):
            # If the start dates of the dataframes are not aligned, the first rows will be NaN
            # We can fill these with the last available informative candle before the start date
            # while still avoiding lookahead bias - as only past data is used.
            first_valid_idx = dataframe[date_merge].first_valid_index()
            if first_valid_idx:
                first_valid_date_merge = dataframe.at[first_valid_idx, date_merge]
                matching_informative_raws = informative[
                    informative[date_merge] < first_valid_date_merge
                ]
                if not matching_informative_raws.empty:
                    dataframe.loc[: first_valid_idx - 1] = dataframe.loc[
                        : first_valid_idx - 1
                    ].fillna(matching_informative_raws.iloc[-1])
    else:
        dataframe = pd.merge(
            dataframe, informative, left_on="date", right_on=date_merge, how="left"
        )
    dataframe = dataframe.drop(date_merge, axis=1)

    return dataframe

class Scalping:

    minimal_roi = {
        "0": 0.050,
        "5": 0.025,
        "10": 0.02,
    }

    stoploss = -0.04
    timeframe = '1m'
    startup_candle_count = 200

    def informative_pairs(self):
        pairs = self.dp.current_whitelist()
        informative_pairs = [(pair, tf) for pair in pairs for tf in ('5m', '15m')]
        return list(set(informative_pairs))

    def populate_indicators_5m(self, df: DataFrame, metadata: dict) -> DataFrame:
        df['ema200'] = ta.EMA(df, timeperiod=200)
        df['ema50'] = ta.EMA(df, timeperiod=50)
        return df

    def populate_indicators_15m(self, df: DataFrame, metadata: dict) -> DataFrame:
        df['ema200'] = ta.EMA(df, timeperiod=200)
        df['ema50'] = ta.EMA(df, timeperiod=50)
        return df

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:


        # Informative 5m
        informative = self.dp.get_pair_dataframe(metadata['pair'], '5m')
        informative = self.populate_indicators_5m(informative, metadata)
        dataframe = merge_informative_pair(dataframe, informative, self.timeframe, '5m', ffill=True)

        # Informative 15m
        informative = self.dp.get_pair_dataframe(metadata['pair'], '15m')
        informative = self.populate_indicators_15m(informative, metadata)
        dataframe = merge_informative_pair(dataframe, informative, self.timeframe, '15m', ffill=True)

        dataframe['ema200'] = ta.EMA(dataframe, timeperiod=200)
        dataframe['ema50'] = ta.EMA(dataframe, timeperiod=50)

        dataframe['sub_o_5'] = 0
        dataframe['sub_o_15'] = 0
        dataframe.loc[(dataframe['ema50_5m'] < dataframe['ema200_5m']), 'sub_o_5'] = 0.0025
        dataframe.loc[(dataframe['ema50_15m'] < dataframe['ema200_15m']), 'sub_o_15'] = 0.0035

        dataframe['ma_o'] = zlema(dataframe, timeperiod=40) * (0.98 - (
                dataframe['sub_o_5'] + dataframe['sub_o_15']
        ))

        dataframe['atr_p'] = ta.ATR(dataframe, timeperiod=14) / dataframe['close']

        bollinger = qtpylib.bollinger_bands(qtpylib.typical_price(dataframe), window=20, stds=2)
        dataframe['bb_middleband'] = bollinger['mid']

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (
                (qtpylib.crossed_below(dataframe['close'], dataframe['ma_o']))
                &
                (dataframe['volume'] > 0)
            ),
            'enter_long'] = 1
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe['exit'] = 0
        return dataframe

    def custom_exit(self, pair: str, trade, current_time: datetime, current_rate: float,
                    current_profit: float, **kwargs) -> Optional[Union[str, bool]]:
        df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        candle1 = df.iloc[-1].squeeze()

        if current_profit >= 0.01 and candle1['atr_p'] < 0.02:
            return 'take_profit_fast'

        if current_rate > candle1['bb_middleband'] * 1.012:
            return 'drop_trade_bb_mid'


def zlema(dataframe, timeperiod: int = 20):
    # increasing number - lowering zlema sensitivity
    zlema_lag = (timeperiod - 1) // 5
    return ta.EMA(2 * dataframe['close'] - dataframe['close'].shift(zlema_lag), timeperiod)
