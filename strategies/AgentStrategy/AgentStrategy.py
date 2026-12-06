import logging
import os
from datetime import datetime

import requests
from freqtrade.strategy.interface import IStrategy
from pandas import DataFrame

logger = logging.getLogger(__name__)

AGENT_SERVICE_URL = os.environ.get("AGENT_SERVICE_URL", "http://agent-service:8000")


class AgentStrategy(IStrategy):
    """Strategy that delegates buy/sell decisions to the Agent Service (multi-agent LLM system)."""

    INTERFACE_VERSION = 3

    timeframe = "1h"

    minimal_roi = {"0": 0.1}
    stoploss = -0.05

    # Agent signal cache: {pair: {signal, confidence, timestamp}}
    _agent_signals: dict = {}
    _signal_ttl_seconds: int = 300  # 5 minutes

    startup_candle_count: int = 50

    def bot_start(self, **kwargs) -> None:
        logger.info("AgentStrategy started. Agent Service URL: %s", AGENT_SERVICE_URL)

    def bot_loop_start(self, current_time: datetime, **kwargs) -> None:
        """Fetch signals from Agent Service for all active pairs."""
        pairlist = self.dp.current_whitelist() if self.dp else []

        for pair in pairlist:
            cached = self._agent_signals.get(pair)
            if cached:
                age = (current_time - cached["timestamp"]).total_seconds()
                if age < self._signal_ttl_seconds:
                    continue

            self._fetch_signal(pair, current_time)

    def _fetch_signal(self, pair: str, current_time: datetime) -> None:
        """Call Agent Service to get trade signal for a pair."""
        try:
            dataframe = self.dp.ohlcv(pair, self.timeframe) if self.dp else None
            if dataframe is None or dataframe.empty:
                return

            tail = dataframe.tail(100)
            ohlcv = {
                "timestamp": tail["date"].astype(int).div(10**6).tolist(),
                "open": tail["open"].tolist(),
                "high": tail["high"].tolist(),
                "low": tail["low"].tolist(),
                "close": tail["close"].tolist(),
                "volume": tail["volume"].tolist(),
            }

            payload = {
                "pair": pair,
                "timeframe": self.timeframe,
                "ohlcv": ohlcv,
                "current_price": float(tail["close"].iloc[-1]),
                "portfolio": {},
            }

            response = requests.post(
                f"{AGENT_SERVICE_URL}/analyze",
                json=payload,
                timeout=120,
            )
            response.raise_for_status()
            data = response.json()

            self._agent_signals[pair] = {
                "signal": data.get("signal", "HOLD"),
                "confidence": data.get("confidence", 0.0),
                "reasoning": data.get("reasoning", ""),
                "timestamp": current_time,
            }

            logger.info(
                "Agent signal for %s: %s (confidence: %.2f)",
                pair,
                data.get("signal"),
                data.get("confidence", 0),
            )

        except requests.RequestException as e:
            logger.warning("Agent Service request failed for %s: %s", pair, e)
        except Exception as e:
            logger.error("Unexpected error fetching signal for %s: %s", pair, e)

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["enter_long"] = 0

        pair = metadata.get("pair", "")
        signal = self._agent_signals.get(pair, {})

        if signal.get("signal") == "BUY" and signal.get("confidence", 0) >= 0.6:
            dataframe.loc[dataframe.index[-1], "enter_long"] = 1
            dataframe.loc[dataframe.index[-1], "enter_tag"] = "agent_buy"

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["exit_long"] = 0

        pair = metadata.get("pair", "")
        signal = self._agent_signals.get(pair, {})

        if signal.get("signal") == "SELL" and signal.get("confidence", 0) >= 0.6:
            dataframe.loc[dataframe.index[-1], "exit_long"] = 1
            dataframe.loc[dataframe.index[-1], "exit_tag"] = "agent_sell"

        return dataframe
