# --- Do not remove these libs ---
from functools import reduce
from pandas import DataFrame
# --------------------------------
import talib.abstract as ta
import qtpylib


# Buy hyperspace params:
entry_params = {
        "base_nb_candles_entry": 12,
        "ewo_high": 3.147,
        "ewo_low": -17.145,
        "low_offset": 0.987,
        "rsi_entry": 57,
    }

# Sell hyperspace params:
exit_params = {
        "base_nb_candles_exit": 22,
        "high_offset": 1.008,
        "high_offset_2": 1.016,
    }

def EWO(dataframe, ema_length=5, ema2_length=3):
    df = dataframe.copy()
    ema1 = ta.EMA(df, timeperiod=ema_length)
    ema2 = ta.EMA(df, timeperiod=ema2_length)
    emadif = (ema1 - ema2) / df['close'] * 100
    return emadif



class Ichi:
    INTERFACE_VERSION = 2
    """
    # ROI table:
    minimal_roi = {
        "0": 0.08,
        "20": 0.04,
        "40": 0.032,
        "87": 0.016,
        "201": 0,
        "202": -1
    }
    """
    @property
    def protections(self):
        return [
            {
                "method": "CooldownPeriod",
                "stop_duration_candles": 5
            },
            {
                "method": "MaxDrawdown",
                "lookback_period_candles": 48,
                "trade_limit": 20,
                "stop_duration_candles": 4,
                "max_allowed_drawdown": 0.2
            },
            {
                "method": "StoplossGuard",
                "lookback_period_candles": 24,
                "trade_limit": 4,
                "stop_duration_candles": 2,
                "only_per_pair": False
            },
            {
                "method": "LowProfitPairs",
                "lookback_period_candles": 6,
                "trade_limit": 2,
                "stop_duration_candles": 60,
                "required_profit": 0.02
            },
            {
                "method": "LowProfitPairs",
                "lookback_period_candles": 24,
                "trade_limit": 4,
                "stop_duration_candles": 2,
                "required_profit": 0.01
            }
        ]

    # ROI table:
    minimal_roi = {
        "0": 0.99,
        "200": -1
    }

    # Stoploss:
    stoploss = -0.04

    # SMAOffset
    base_nb_candles_entry = entry_params['base_nb_candles_entry']
    base_nb_candles_exit = exit_params['base_nb_candles_exit']
    low_offset = entry_params['low_offset']
    high_offset = exit_params['high_offset']
    high_offset_2 = exit_params['high_offset_2']

    # Protection
    fast_ewo = 50
    slow_ewo = 200
    ewo_low = entry_params['ewo_low']
    ewo_high = entry_params['ewo_high']
    rsi_entry = entry_params['rsi_entry']

    # Trailing stop:
    trailing_stop = True
    trailing_stop_positive = 0.001
    trailing_stop_positive_offset = 0.02
    trailing_only_offset_is_reached = True

    # Sell signal
    use_exit_signal = True
    exit_profit_only = True
    exit_profit_offset = 0.01
    ignore_roi_if_entry_signal = False

    ## Optional order time in force.
    order_time_in_force = {
        'entry': 'gtc',
        'exit': 'gtc'
    }

    # Optimal timeframe for the strategy
    timeframe = '5m'
    inf_1h = '1h'

    process_only_new_candles = True
    startup_candle_count = 400

    plot_config = {
        'main_plot': {
            'ma_entry': {'color': 'orange'},
            'ma_exit': {'color': 'orange'},
        },
    }



    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:

        # Calculate all ma_entry values
        for val in range(5, 80):
            dataframe[f'ma_entry_{val}'] = ta.EMA(dataframe, timeperiod=val)

        # Calculate all ma_exit values
        for val in range(5, 80):
            dataframe[f'ma_exit_{val}'] = ta.EMA(dataframe, timeperiod=val)
        
        dataframe['hma_50'] = qtpylib.hull_moving_average(dataframe['close'], window=50)
        

        dataframe['sma_9'] = ta.SMA(dataframe, timeperiod=9)
        dataframe['EWO'] = EWO(dataframe, self.fast_ewo, self.slow_ewo)
        
        # RSI
        dataframe['rsi'] = ta.RSI(dataframe, timeperiod=14)
        dataframe['rsi_fast'] = ta.RSI(dataframe, timeperiod=4)
        dataframe['rsi_slow'] = ta.RSI(dataframe, timeperiod=20)


        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        conditions = []

        conditions.append(
            (   

                (dataframe['rsi_fast'] <35)&
                (dataframe['close'] < (dataframe[f'ma_entry_{self.base_nb_candles_entry}'] * self.low_offset)) &
                (dataframe['EWO'] > self.ewo_high) &
                (dataframe['rsi'] < self.rsi_entry) &
                (dataframe['volume'] > 0)&
                (dataframe['close'] < (dataframe[f'ma_exit_{self.base_nb_candles_exit}'] * self.high_offset))
                

            )
        )

        conditions.append(
            (   
                

                (dataframe['rsi_fast'] < 35)&
                (dataframe['close'] < (dataframe[f'ma_entry_{self.base_nb_candles_entry}'] * self.low_offset)) &
                (dataframe['EWO'] < self.ewo_low) &
                (dataframe['volume'] > 0)&
                (dataframe['close'] < (dataframe[f'ma_exit_{self.base_nb_candles_exit}'] * self.high_offset))
                
            )
        )

        if conditions:
            dataframe.loc[
                reduce(lambda x, y: x | y, conditions),
                'enter_long'
            ]=1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        conditions = []

        conditions.append(
            (   (dataframe['close']>dataframe['hma_50'])&
                (dataframe['close'] > (dataframe[f'ma_exit_{self.base_nb_candles_exit}'] * self.high_offset_2)) &
                (dataframe['rsi']>50)&
                (dataframe['volume'] > 0)&
                (dataframe['rsi_fast']>dataframe['rsi_slow'])

            )
            |
            (
                (dataframe['close']<dataframe['hma_50'])&
                (dataframe['close'] > (dataframe[f'ma_exit_{self.base_nb_candles_exit}'] * self.high_offset)) &
                (dataframe['volume'] > 0)&
                (dataframe['rsi_fast']>dataframe['rsi_slow'])
            )    
            
        )

        if conditions:
            dataframe.loc[
                reduce(lambda x, y: x | y, conditions),
                'exit_long'
            ]=1

        return dataframe
