"""
Strategy interface - the base class for all trading strategies.
"""

import logging
from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import pandas as pd

from ripfreq.enums import ExitType, SignalDirection, SignalType


logger = logging.getLogger(__name__)


class IStrategy(ABC):
    """
    Interface for trading strategies.
    
    Strategies must implement:
    - populate_indicators: Add technical indicators
    - populate_entry_trend: Define entry signals
    - populate_exit_trend: Define exit signals
    """
    
    # Strategy metadata
    INTERFACE_VERSION: int = 1
    
    # Minimum required candles for this strategy to work
    startup_candle_count: int = 0
    
    # Optimal timeframe for this strategy
    timeframe: str = "5m"
    
    # Can this strategy short?
    can_short: bool = False
    
    # Stoploss settings
    stoploss: float = -0.10  # 10% stoploss
    trailing_stop: bool = False
    trailing_stop_positive: Optional[float] = None
    trailing_stop_positive_offset: float = 0.0
    trailing_only_offset_is_reached: bool = False
    
    # Use custom stoploss function
    use_custom_stoploss: bool = False
    
    # ROI table (minutes: percentage)
    minimal_roi: dict[int, float] = {
        0: 0.10,  # 10% profit target
    }
    
    # Order types
    order_types: dict[str, str] = {
        "entry": "limit",
        "exit": "limit",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }
    
    # Order time in force
    order_time_in_force: dict[str, str] = {
        "entry": "GTC",
        "exit": "GTC",
    }
    
    # Position adjustment
    position_adjustment_enable: bool = False
    max_entry_position_adjustment: int = -1
    
    # Protections
    protections: list[dict] = []
    
    # Internal references (set by bot)
    dp = None  # DataProvider
    wallets = None  # Wallet manager
    config: dict[str, Any] = {}
    
    def __init__(self, config: dict[str, Any]) -> None:
        """
        Initialize strategy.
        
        :param config: Bot configuration
        """
        self.config = config
        self._last_candle_seen: dict[str, datetime] = {}
    
    def get_strategy_name(self) -> str:
        """Return strategy class name."""
        return self.__class__.__name__
    
    # =========================================================================
    # Abstract methods - MUST be implemented by strategy
    # =========================================================================
    
    @abstractmethod
    def populate_indicators(
        self,
        dataframe: pd.DataFrame,
        metadata: dict,
    ) -> pd.DataFrame:
        """
        Populate indicators that will be used for entry/exit signals.
        
        :param dataframe: DataFrame with OHLCV data
        :param metadata: Additional metadata (pair info, etc.)
        :return: DataFrame with indicators added
        """
        return dataframe
    
    @abstractmethod
    def populate_entry_trend(
        self,
        dataframe: pd.DataFrame,
        metadata: dict,
    ) -> pd.DataFrame:
        """
        Populate entry signals.
        
        Set 'enter_long' column to 1 for long entries.
        Set 'enter_short' column to 1 for short entries (if can_short=True).
        Optionally set 'enter_tag' for entry tagging.
        
        :param dataframe: DataFrame with indicators
        :param metadata: Additional metadata
        :return: DataFrame with entry signals
        """
        return dataframe
    
    @abstractmethod
    def populate_exit_trend(
        self,
        dataframe: pd.DataFrame,
        metadata: dict,
    ) -> pd.DataFrame:
        """
        Populate exit signals.
        
        Set 'exit_long' column to 1 for long exits.
        Set 'exit_short' column to 1 for short exits (if can_short=True).
        Optionally set 'exit_tag' for exit tagging.
        
        :param dataframe: DataFrame with indicators
        :param metadata: Additional metadata
        :return: DataFrame with exit signals
        """
        return dataframe
    
    # =========================================================================
    # Optional callbacks - can be overridden by strategy
    # =========================================================================
    
    def bot_start(self, **kwargs) -> None:
        """
        Called once at bot startup.
        Override to perform initialization.
        """
        pass
    
    def bot_loop_start(self, current_time: Optional[datetime] = None, **kwargs) -> None:
        """
        Called at the beginning of each bot iteration.
        Override to perform actions at each loop.
        """
        pass
    
    def confirm_trade_entry(
        self,
        pair: str,
        order_type: str,
        amount: float,
        rate: float,
        time_in_force: str,
        current_time: datetime,
        entry_tag: Optional[str],
        side: str,
        **kwargs,
    ) -> bool:
        """
        Called before entering a trade.
        Return True to allow entry, False to block.
        
        :param pair: Trading pair
        :param order_type: Order type (limit/market)
        :param amount: Order amount
        :param rate: Entry rate
        :param time_in_force: Time in force
        :param current_time: Current time
        :param entry_tag: Entry tag
        :param side: Order side (buy/sell)
        :return: True if entry is allowed
        """
        return True
    
    def confirm_trade_exit(
        self,
        pair: str,
        trade: Any,
        order_type: str,
        amount: float,
        rate: float,
        time_in_force: str,
        exit_reason: str,
        current_time: datetime,
        **kwargs,
    ) -> bool:
        """
        Called before exiting a trade.
        Return True to allow exit, False to block.
        
        :param pair: Trading pair
        :param trade: Trade object
        :param order_type: Order type
        :param amount: Order amount
        :param rate: Exit rate
        :param time_in_force: Time in force
        :param exit_reason: Reason for exit
        :param current_time: Current time
        :return: True if exit is allowed
        """
        return True
    
    def custom_stoploss(
        self,
        pair: str,
        trade: Any,
        current_time: datetime,
        current_rate: float,
        current_profit: float,
        after_fill: bool,
        **kwargs,
    ) -> Optional[float]:
        """
        Custom stoploss logic.
        Return the stoploss value (negative) or None to use default.
        
        :param pair: Trading pair
        :param trade: Trade object
        :param current_time: Current time
        :param current_rate: Current price
        :param current_profit: Current profit ratio
        :param after_fill: Whether this is called after a fill
        :return: Custom stoploss value or None
        """
        return None
    
    def custom_exit(
        self,
        pair: str,
        trade: Any,
        current_time: datetime,
        current_rate: float,
        current_profit: float,
        **kwargs,
    ) -> Optional[str]:
        """
        Custom exit logic.
        Return exit tag string to exit, None to not exit.
        
        :param pair: Trading pair
        :param trade: Trade object
        :param current_time: Current time
        :param current_rate: Current price
        :param current_profit: Current profit ratio
        :return: Exit tag or None
        """
        return None
    
    def custom_entry_price(
        self,
        pair: str,
        trade: Any,
        current_time: datetime,
        proposed_rate: float,
        entry_tag: Optional[str],
        side: str,
        **kwargs,
    ) -> float:
        """
        Custom entry price logic.
        Return the price to use for entry.
        
        :param pair: Trading pair
        :param trade: Trade object (None for new trade)
        :param current_time: Current time
        :param proposed_rate: Proposed entry rate
        :param entry_tag: Entry tag
        :param side: Order side
        :return: Price to use for entry
        """
        return proposed_rate
    
    def custom_exit_price(
        self,
        pair: str,
        trade: Any,
        current_time: datetime,
        proposed_rate: float,
        exit_tag: Optional[str],
        side: str,
        **kwargs,
    ) -> float:
        """
        Custom exit price logic.
        Return the price to use for exit.
        
        :param pair: Trading pair
        :param trade: Trade object
        :param current_time: Current time
        :param proposed_rate: Proposed exit rate
        :param exit_tag: Exit tag
        :param side: Order side
        :return: Price to use for exit
        """
        return proposed_rate
    
    def custom_stake_amount(
        self,
        pair: str,
        current_time: datetime,
        current_rate: float,
        proposed_stake: float,
        min_stake: Optional[float],
        max_stake: float,
        leverage: float,
        entry_tag: Optional[str],
        side: str,
        **kwargs,
    ) -> float:
        """
        Custom stake amount logic.
        Return the stake amount to use.
        
        :param pair: Trading pair
        :param current_time: Current time
        :param current_rate: Current price
        :param proposed_stake: Proposed stake amount
        :param min_stake: Minimum stake
        :param max_stake: Maximum stake
        :param leverage: Leverage to use
        :param entry_tag: Entry tag
        :param side: Order side
        :return: Stake amount to use
        """
        return proposed_stake
    
    def leverage(
        self,
        pair: str,
        current_time: datetime,
        current_rate: float,
        proposed_leverage: float,
        max_leverage: float,
        side: str,
        entry_tag: Optional[str],
        **kwargs,
    ) -> float:
        """
        Custom leverage logic.
        Return the leverage to use.
        
        :param pair: Trading pair
        :param current_time: Current time
        :param current_rate: Current price
        :param proposed_leverage: Proposed leverage
        :param max_leverage: Maximum allowed leverage
        :param side: Order side
        :param entry_tag: Entry tag
        :return: Leverage to use
        """
        return 1.0
    
    # =========================================================================
    # Internal methods
    # =========================================================================
    
    def analyze(
        self,
        dataframe: pd.DataFrame,
        metadata: dict,
    ) -> pd.DataFrame:
        """
        Run the strategy analysis on a dataframe.
        
        :param dataframe: DataFrame with OHLCV data
        :param metadata: Metadata dict
        :return: Analyzed DataFrame with signals
        """
        # Initialize signal columns
        dataframe = self._initialize_signal_columns(dataframe)
        
        # Populate indicators
        dataframe = self.populate_indicators(dataframe, metadata)
        
        # Populate entry signals
        dataframe = self.populate_entry_trend(dataframe, metadata)
        
        # Populate exit signals
        dataframe = self.populate_exit_trend(dataframe, metadata)
        
        return dataframe
    
    def _initialize_signal_columns(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Initialize signal columns with default values."""
        dataframe["enter_long"] = 0
        dataframe["exit_long"] = 0
        dataframe["enter_tag"] = ""
        dataframe["exit_tag"] = ""
        
        if self.can_short:
            dataframe["enter_short"] = 0
            dataframe["exit_short"] = 0
        
        return dataframe
    
    def get_entry_signal(
        self,
        pair: str,
        timeframe: str,
        dataframe: pd.DataFrame,
    ) -> tuple[Optional[SignalDirection], Optional[str]]:
        """
        Get entry signal from the last row of analyzed dataframe.
        
        :param pair: Trading pair
        :param timeframe: Timeframe
        :param dataframe: Analyzed dataframe
        :return: Tuple of (signal_direction, entry_tag) or (None, None)
        """
        if len(dataframe) == 0:
            return None, None
        
        last_row = dataframe.iloc[-1]
        
        # Check long entry
        if last_row.get("enter_long", 0) == 1:
            return SignalDirection.LONG, last_row.get("enter_tag", None)
        
        # Check short entry
        if self.can_short and last_row.get("enter_short", 0) == 1:
            return SignalDirection.SHORT, last_row.get("enter_tag", None)
        
        return None, None
    
    def should_exit(
        self,
        trade: Any,
        rate: float,
        current_time: datetime,
        enter: bool,
        exit_: bool,
        low: Optional[float] = None,
        high: Optional[float] = None,
    ) -> list[tuple[ExitType, str]]:
        """
        Determine if a trade should exit.
        
        :param trade: Trade object
        :param rate: Current rate
        :param current_time: Current time
        :param enter: Entry signal present
        :param exit_: Exit signal present
        :param low: Candle low
        :param high: Candle high
        :return: List of (exit_type, exit_tag) tuples
        """
        exits = []
        
        # Check stoploss
        current_profit = trade.calc_profit_ratio(rate)
        if current_profit <= self.stoploss:
            exits.append((ExitType.STOP_LOSS, "stoploss"))
        
        # Check ROI
        trade_duration = (current_time - trade.open_date).total_seconds() / 60
        for minutes, roi in sorted(self.minimal_roi.items()):
            if trade_duration >= minutes and current_profit >= roi:
                exits.append((ExitType.ROI, f"roi_{minutes}"))
                break
        
        # Check exit signal
        if exit_:
            exits.append((ExitType.EXIT_SIGNAL, "exit_signal"))
        
        # Check custom exit
        custom_exit_tag = self.custom_exit(
            pair=trade.pair,
            trade=trade,
            current_time=current_time,
            current_rate=rate,
            current_profit=current_profit,
        )
        if custom_exit_tag:
            exits.append((ExitType.CUSTOM_EXIT, custom_exit_tag))
        
        return exits
