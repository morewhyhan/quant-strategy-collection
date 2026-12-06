#!/usr/bin/env python3
"""
LightGBM-based strategy for freqtrade
"""
import logging
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
import os
import sys

from freqtrade.strategy import IStrategy, CategoricalParameter, DecimalParameter, IntParameter
from freqtrade.strategy.interface import IStrategy
from pandas import DataFrame
from datetime import datetime, timedelta
from functools import reduce

# Path manipulation to ensure prediction_models.py is found
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import our prediction model
from user_data.strategies.prediction_models import LightGBMPredictionModel

logger = logging.getLogger(__name__)

class LightGBMStrategy(IStrategy):
    """
    Strategy using LightGBM to predict price direction.
    This strategy predicts whether price will go up or down in the next period
    and makes trade decisions based on these predictions.
    """
    
    # Strategy interface version - allow new iterations of the strategy interface.
    INTERFACE_VERSION = 3

    # Minimal ROI designed for the strategy.
    minimal_roi = {
        "0": 0.05,  # 5% profit is enough to sell
        "240": 0.02,  # After 4 hours, 2% profit is enough to sell
        "1440": 0.01,  # After 24 hours, 1% profit is enough to sell
    }

    # Optimal stoploss designed for the strategy.
    stoploss = -0.1  # 10% stop loss

    # Trailing stoploss
    trailing_stop = False
    trailing_stop_positive = 0.01
    trailing_stop_positive_offset = 0.02
    trailing_only_offset_is_reached = True

    # Optimal timeframe for the strategy.
    timeframe = '1d'

    # Optional order type mapping.
    order_types = {
        'entry': 'limit',
        'exit': 'limit',
        'stoploss': 'market',
        'stoploss_on_exchange': False
    }
    
    # Optional time in force for orders
    order_time_in_force = {
        'entry': 'gtc',
        'exit': 'gtc'
    }
    
    # Define hyperparameters that can be optimized
    entry_threshold = DecimalParameter(0.5, 0.9, default=0.55, space='buy', optimize=True)
    exit_threshold = DecimalParameter(0.1, 0.5, default=0.45, space='sell', optimize=True)
    
    # Run "populate_indicators" only for new candle.
    process_only_new_candles = True

    # These values can be overridden in the "ask_strategy" section in the config.
    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False

    # Number of candles the strategy requires before producing valid signals
    startup_candle_count: int = 200

    # Dictionary to store prediction models
    prediction_models = {}

    def __init__(self, config: dict) -> None:
        """
        Initialize the strategy
        :param config: Config from freqtrade
        """
        super().__init__(config)
        self.model_dir = os.path.join(config['user_data_dir'], 'models/lightgbm')
        
        # Ensure model directory exists
        os.makedirs(self.model_dir, exist_ok=True)
    
    def get_prediction_model(self, pair: str) -> LightGBMPredictionModel:
        """
        Get or create a prediction model for a pair
        :param pair: Trading pair
        :return: Prediction model
        """
        if pair not in self.prediction_models:
            self.prediction_models[pair] = LightGBMPredictionModel(
                pair=pair,
                timeframe=self.timeframe,
                model_dir=self.model_dir
            )
        
        return self.prediction_models[pair]
    
    def informative_pairs(self) -> List[Tuple[str, str]]:
        """
        Define additional, informative pair/interval combinations to be cached from the exchange.
        These pair/interval combinations are non-tradeable, unless they are part
        of the whitelist as well.
        For more information, please consult the documentation
        :return: List of tuples in the format (pair, interval)
        """
        # For this strategy, we don't need additional pairs
        return []

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Adds several different TA indicators to the given DataFrame

        Performance Note: For the best performance be frugal on the number of indicators
        you are using. Let uncomment only the indicator you are using in your strategies
        or your hyperopt configuration, otherwise you will waste your memory and CPU usage.
        :param dataframe: Dataframe with data from the exchange
        :param metadata: Additional information, like the currently traded pair
        :return: a Dataframe with all mandatory indicators for the strategies
        """
        # We don't need to calculate indicators here as our model does that internally
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Based on TA indicators, populates the entry signal for the given dataframe
        :param dataframe: DataFrame
        :param metadata: Additional information, like the currently traded pair
        :return: DataFrame with entry columns populated
        """
        pair = metadata['pair']
        
        # Get prediction model for this pair
        model = self.get_prediction_model(pair)
        
        # Make predictions
        predictions, success = model.predict(dataframe)
        
        if not success:
            # If prediction failed, don't generate any signals
            dataframe['enter_long'] = 0
            dataframe['enter_short'] = 0
            return dataframe
        
        # Store predictions in dataframe for potential future use
        dataframe['prediction'] = predictions
        
        # Generate entry signals based on predictions
        # Long entry when prediction confidence is above threshold
        dataframe['enter_long'] = (predictions > self.entry_threshold.value).astype(int)
        
        # Short entry is optional - uncomment if you want to use short positions
        # dataframe['enter_short'] = (predictions < (1 - self.entry_threshold.value)).astype(int)
        dataframe['enter_short'] = 0  # Disable short for now
        
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Based on TA indicators, populates the exit signal for the given dataframe
        :param dataframe: DataFrame
        :param metadata: Additional information, like the currently traded pair
        :return: DataFrame with exit columns populated
        """
        pair = metadata['pair']
        
        # If we already have predictions from entry trend, use them
        if 'prediction' in dataframe.columns:
            predictions = dataframe['prediction']
        else:
            # Otherwise, get prediction model for this pair and make predictions
            model = self.get_prediction_model(pair)
            predictions, success = model.predict(dataframe)
            
            if not success:
                # If prediction failed, don't generate any signals
                dataframe['exit_long'] = 0
                dataframe['exit_short'] = 0
                return dataframe
            
            # Store predictions in dataframe for potential future use
            dataframe['prediction'] = predictions
        
        # Generate exit signals based on predictions
        # Exit long when prediction confidence is below threshold
        dataframe['exit_long'] = (predictions < self.exit_threshold.value).astype(int)
        
        # Exit short is optional - uncomment if you want to use short positions
        # dataframe['exit_short'] = (predictions > (1 - self.exit_threshold.value)).astype(int)
        dataframe['exit_short'] = 0  # Disable short for now
        
        return dataframe
    
    def confirm_trade_entry(self, pair: str, order_type: str, amount: float, rate: float, 
                          time_in_force: str, current_time: datetime, entry_tag: Optional[str],
                          side: str, **kwargs) -> bool:
        """
        Optional callback that can be used to confirm trade entries.
        """
        # Get dataframe for this pair
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        
        if dataframe.empty:
            return False

        # Get last prediction
        last_prediction = dataframe['prediction'].iloc[-1]
        
        # Additional safety check - confirm entry only if prediction confidence is high
        if side == 'long' and last_prediction >= self.entry_threshold.value:
            logger.info(f"Trade entry confirmed for {pair} with prediction value: {last_prediction:.4f}")
            return True
        elif side == 'short' and last_prediction <= (1 - self.entry_threshold.value):
            logger.info(f"Trade entry confirmed for {pair} with prediction value: {last_prediction:.4f}")
            return True
        
        logger.info(f"Trade entry rejected for {pair} with prediction value: {last_prediction:.4f}")
        return False
    
    def confirm_trade_exit(self, pair: str, trade, order_type: str, amount: float, rate: float, 
                           time_in_force: str, exit_reason: str, current_time: datetime, 
                           **kwargs) -> bool:
        """
        Optional callback that can be used to confirm trade exits.
        """
        # Get dataframe for this pair
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        
        if dataframe.empty:
            return False
        
        # Get last prediction
        last_prediction = dataframe['prediction'].iloc[-1]
        
        # Additional safety check
        if (trade.is_short and last_prediction >= (1 - self.exit_threshold.value)) or \
           (not trade.is_short and last_prediction <= self.exit_threshold.value):
            logger.info(f"Trade exit confirmed for {pair} with prediction value: {last_prediction:.4f}")
            return True
        
        # If exit reason is stop loss or ROI, always allow exit
        if exit_reason in ['stop_loss', 'roi']:
            return True
        
        logger.info(f"Trade exit rejected for {pair} with prediction value: {last_prediction:.4f}")
        return False
