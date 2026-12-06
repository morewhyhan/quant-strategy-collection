# --- Do not remove these libs ---
from functools import reduce
from pandas import DataFrame

# --------------------------------
import talib.abstract as ta
import qtpylib
from datetime import datetime

import qtpylib

# @Rallipanos

# Buy hyperspace params:
entry_params = {
    "base_nb_candles_entry": 10,
    "base_nb_candles_entry2": 12,
    "base_nb_candles_entry3": 12,
    "base_nb_candles_exitb": 25,
    "base_nb_candles_exitb2": 34,
    "base_nb_candles_exitb3": 21,
    "ewo_high": 3.406,
    "ewo_high_2": 1.8,
    "ewo_low": -18.639,
    "high_offset": 1.02,
    "high_offset2": 0.968,
    "high_offset3": 0.988,
    "low_offset": 0.984,
    "low_offset_2": 0.95,
    "rsi_entry": 62,  # value loaded from strategy
    "rsi_entry2": 31,  # value loaded from strategy
    "rsifast2_entry": 67,  # value loaded from strategy
    "rsifast3_entry": 70,  # value loaded from strategy
    "rsifast_entry": 42,  # value loaded from strategy
}

# Sell hyperspace params:
exit_params = {
    "base_nb_candles_exit": 38,
    "base_nb_candles_exit2": 19,
    "high_offset_2": 1.004,
    "high_offset_exit": 1.006,
    "rsi_exit": 51,
    # "bbw_exit_tres": 1.155,
    # "bbw_exit_tres2": 0.113,
    "bbw_exit_tres": 3.261,
    "bbw_exit_tres2": 0.073,
    "cte_pro_tres": -0.098,
    "cte_pro_tres2": 0.131,
}


def EWO(dataframe, ema_length=5, ema2_length=35):
    df = dataframe.copy()
    ema1 = ta.EMA(df, timeperiod=ema_length)
    ema2 = ta.EMA(df, timeperiod=ema2_length)
    emadif = (ema1 - ema2) / df["low"] * 100
    return emadif


class Smaoffset_hov_roi_chgx_ftr:
    config = {
        "max_open_trades": 4,
        "stake_currency": "BUSD",
        "stake_amount": "unlimited",
        "amend_last_stake_amount": True,
        "tradable_balance_ratio": 0.99,
        "fiat_display_currency": "USD",
        "timeframe": "5m",
        "dry_run": False,
        "dry_run_wallet": 10000,
        "db_url": "sqlite:///tradesv3.sqlite",
        "unfilledtimeout": {
            "buy": 5,
            "sell": 5
        },
        "bid_strategy": {
            "price_side": "bid",
            "ask_last_balance": 0.0,
            "use_order_book": False,
            "order_book_top": 1,
            "check_depth_of_market": {
                "enabled": False,
                "bids_to_ask_delta": 1
            }
        },
        "ask_strategy": {
            "price_side": "bid",
            "use_order_book": False,
            "order_book_min": 1,
            "order_book_max": 1,
        },
        "order_types": {
            "buy": "limit",
            "sell": "market",
            "emergencysell": "limit",
            "forcesell": "limit",
            "stoploss": "market",
            "stoploss_on_exchange": False,
            "stoploss_on_exchange_interval": 60,
            "stoploss_on_exchange_limit_ratio": 0.995,
        },
        "exchange": {
            "name": "binance",
            "ccxt_config": {
                "enableRateLimit": False
            },
            "ccxt_async_config":
            {
            "enableRateLimit": False,
            "rateLimit": 0
            },
            "pair_whitelist": [
            ],
            "pair_blacklist": [
            "AUD/BUSD",
            "BRL/BUSD",
            "CAD/BUSD",
            "CHF/BUSD",
            "CLP/BUSD",
            "CNY/BUSD",
            "CZK/BUSD",
            "DKK/BUSD",
            "EUR/BUSD",
            "GBP/BUSD",
            "HKD/BUSD",
            "HUF/BUSD",
            "IDR/BUSD",
            "ILS/BUSD",
            "INR/BUSD",
            "JPY/BUSD",
            "KRW/BUSD",
            "MXN/BUSD",
            "MYR/BUSD",
            "NOK/BUSD",
            "NZD/BUSD",
            "PHP/BUSD",
            "PKR/BUSD",
            "PLN/BUSD",
            "RUB/BUSD",
            "SEK/BUSD",
            "SGD/BUSD",
            "THB/BUSD",
            "TRY/BUSD",
            "TWD/BUSD",
            "ZAR/BUSD",
            "USD/BUSD",
            "USDC/BUSD",
            "USDT/BUSD",
            "SUSD/BUSD",
            "TUSD/BUSD",
            "PAX/BUSD",
            "PAXG/BUSD",
            ".*DOWN/BUSD",
            ".*UP/BUSD",
            ".*BULL/BUSD",
            ".*BEAR/BUSD",
            "(ACM|ATM|ASR|BAR|JUV|OG|PSG|TRA)/BUSD?",
            ]
        },
        "pairlists": [
        {
            "method": "VolumePairList",
            "number_assets": 50,
            "sort_key": "quoteVolume",
            "min_value": 0,
            "refresh_period": 2700,
            },
            {"method": "AgeFilter", "min_days_listed": 7},
            {"method": "PriceFilter", "low_price_ratio": 0.01},
            {
                "method": "VolatilityFilter",
                "lookback_days": 3,
                "min_volatility": 0.01,
                "max_volatility": 0.75,
                "refresh_period": 1800
            },
            {
            "method": "RangeStabilityFilter",
            "lookback_days": 3,
            "min_rate_of_change": 0.1,
            "refresh_period": 1440
            },
        ],
        "telegram": {
            "enabled": True,
        },
        "initial_state": "running",
        "forcebuy_enable": True,
        "internals":
        {
            "process_throttle_secs": 1
        },
        "api_server": {
            "enabled": True,
            "listen_ip_address": "0.0.0.0",
            "listen_port": 8080,
            "verbosity": "info",
            "enable_openapi": False,
            "jwt_secret_key": "somethingrandom",
            "CORS_origins": [],
            "username": "",
            "password": ""
        },
    }
    INTERFACE_VERSION = 2

    minimal_roi = {
        # "0": 0.283,
        # "40": 0.086,
        # "99": 0.036,
        "0": 0.05
    }

    # Stoploss:
    stoploss = -0.04

    # SMAOffset
    base_nb_candles_entry = entry_params["base_nb_candles_entry"]
    base_nb_candles_entry2 = entry_params["base_nb_candles_entry2"]
    base_nb_candles_entry3 = entry_params["base_nb_candles_entry3"]
    base_nb_candles_exitb = entry_params["base_nb_candles_exitb"]
    base_nb_candles_exitb2 = entry_params["base_nb_candles_exitb2"]
    base_nb_candles_exitb3 = entry_params["base_nb_candles_exitb3"]
    base_nb_candles_exit = exit_params["base_nb_candles_exit"]
    base_nb_candles_exit2 = exit_params["base_nb_candles_exit2"]
    low_offset = entry_params["low_offset"]
    low_offset_2 = entry_params["low_offset_2"]
    high_offset = entry_params["high_offset"]
    high_offset2 = entry_params["high_offset2"]
    high_offset3 = entry_params["high_offset3"]
    high_offset_2 = exit_params["high_offset_2"]
    high_offset_exit = exit_params["high_offset_exit"]

    # Protection
    fast_ewo = 50
    slow_ewo = 200
    ewo_low = entry_params["ewo_low"]
    ewo_high = entry_params["ewo_high"]
    ewo_high_2 = entry_params["ewo_high_2"]
    rsi_entry = entry_params["rsi_entry"]
    rsi_entry2 = entry_params["rsi_entry2"]
    rsifast_entry = entry_params["rsifast_entry"]
    rsifast2_entry = entry_params["rsifast2_entry"]
    rsifast3_entry = entry_params["rsifast3_entry"]
    rsi_exit = exit_params["rsi_exit"]
    bbw_exit_tres = exit_params["bbw_exit_tres"]
    bbw_exit_tres2 = exit_params["bbw_exit_tres2"]
    cte_pro_tres = exit_params["cte_pro_tres"]
    cte_pro_tres2 = exit_params["cte_pro_tres2"]

    # perchg_roll1_entry = IntParameter(10, 300, default=entry_params['perchg_roll1_entry'], space='entry', optimize=False)
    # perchg_tres1_entry = DecimalParameter(0, 1, default=entry_params['perchg_tres1_entry'], decimals=3, space='entry', optimize=False)
    # perchg_roll2_entry = IntParameter(30, 300, default=entry_params['perchg_roll2_entry'], space='entry', optimize=False)
    # perchg_tres2_entry = DecimalParameter(0, 1, default=entry_params['perchg_tres2_entry'], decimals=3, space='entry', optimize=False)
    # perchg_roll3_entry = IntParameter(30, 300, default=entry_params['perchg_roll3_entry'], space='entry', optimize=False)
    # perchg_tres3_entry = DecimalParameter(0, 1, default=entry_params['perchg_tres3_entry'], decimals=3, space='entry', optimize=False)

    # Trailing stop:
    trailing_stop = False
    trailing_stop_positive = 0.01
    trailing_stop_positive_offset = 0.03
    trailing_only_offset_is_reached = True

    # Sell signal
    use_exit_signal = True
    exit_profit_only = False
    exit_profit_offset = 0.01
    ignore_roi_if_entry_signal = False

    # Optional order time in force.
    order_time_in_force = {"entry": "gtc", "exit": "gtc"}

    # Optimal timeframe for the strategy
    timeframe = "5m"
    inf_1h = "1h"

    process_only_new_candles = True
    startup_candle_count = 200
    use_custom_stoploss = False

    slippage_protection = {"retries": 3, "max_slippage": -0.02}

    def confirm_trade_exit(
        self,
        pair: str,
        trade,
        order_type: str,
        amount: float,
        rate: float,
        time_in_force: str,
        exit_reason: str,
        current_time: datetime,
        **kwargs,
    ) -> bool:

        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        last_candle = dataframe.iloc[-1].squeeze()

        if last_candle is not None:
            if exit_reason in ["exit_signal"]:
                if (last_candle["hma_50"] * 1.149 > last_candle["ema_100"]) and (
                    last_candle["close"] < last_candle["ema_100"] * 0.951
                ):  # *1.2
                    return False

            current_profit = trade.calc_profit(rate)
            if (
                current_profit < self.cte_pro_tres
                and last_candle["bbw"] < self.bbw_exit_tres
                and last_candle["ema_50"] > last_candle["ema_200"]
            ):
                return False
            if (
                current_profit < self.cte_pro_tres2
                and last_candle["bbw"] < self.bbw_exit_tres2
                and last_candle["ema_50"] < last_candle["ema_200"]
            ):
                return False

        # slippage
        try:
            state = self.slippage_protection["__pair_retries"]
        except KeyError:
            state = self.slippage_protection["__pair_retries"] = {}

        candle = dataframe.iloc[-1].squeeze()

        slippage = (rate / candle["close"]) - 1
        if slippage < self.slippage_protection["max_slippage"]:
            pair_retries = state.get(pair, 0)
            if pair_retries < self.slippage_protection["retries"]:
                state[pair] = pair_retries + 1
                return False

        state[pair] = 0

        return True

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:

        # Calculate all ma_entry & ma_exit values
        dataframe[f"ma_entry_{self.base_nb_candles_entry}"] = ta.EMA(
            dataframe, timeperiod=self.base_nb_candles_entry
        )
        dataframe[f"ma_entry_{self.base_nb_candles_entry2}"] = ta.EMA(
            dataframe, timeperiod=self.base_nb_candles_entry2
        )
        dataframe[f"ma_entry_{self.base_nb_candles_entry3}"] = ta.EMA(
            dataframe, timeperiod=self.base_nb_candles_entry3
        )
        dataframe[f"ma_exit_{self.base_nb_candles_exit}"] = ta.EMA(
            dataframe, timeperiod=self.base_nb_candles_exit
        )
        dataframe[f"ma_exit_{self.base_nb_candles_exit2}"] = ta.EMA(
            dataframe, timeperiod=self.base_nb_candles_exit2
        )
        dataframe[f"ma_exit_{self.base_nb_candles_exitb}"] = ta.EMA(
            dataframe, timeperiod=self.base_nb_candles_exitb
        )
        dataframe[f"ma_exit_{self.base_nb_candles_exitb2}"] = ta.EMA(
            dataframe, timeperiod=self.base_nb_candles_exitb2
        )
        dataframe[f"ma_exit_{self.base_nb_candles_exitb3}"] = ta.EMA(
            dataframe, timeperiod=self.base_nb_candles_exitb3
        )

        dataframe["hma_50"] = qtpylib.hull_moving_average(dataframe["close"], window=50)
        dataframe["ema_50"] = ta.EMA(dataframe, timeperiod=50)
        dataframe["ema_100"] = ta.EMA(dataframe, timeperiod=100)
        dataframe["ema_200"] = ta.EMA(dataframe, timeperiod=200)

        dataframe["sma_9"] = ta.SMA(dataframe, timeperiod=9)
        # Elliot
        dataframe["EWO"] = EWO(dataframe, self.fast_ewo, self.slow_ewo)

        # RSI
        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)
        dataframe["rsi_fast"] = ta.RSI(dataframe, timeperiod=4)
        dataframe["rsi_slow"] = ta.RSI(dataframe, timeperiod=20)

        # BBW
        bollinger = qtpylib.bollinger_bands(qtpylib.typical_price(dataframe), window=240, stds=2)
        dataframe["bb_lowerband"] = bollinger["lower"]
        dataframe["bb_middleband"] = bollinger["mid"]
        dataframe["bb_upperband"] = bollinger["upper"]
        dataframe["bbw"] = (dataframe["bb_upperband"] - dataframe["bb_lowerband"]) / dataframe["bb_middleband"]

        # # Percent Change in rolling window
        # if self.config['runmode'] == 'hyperopt':
        #     for val in range(3,301):
        #         dataframe[f'perchg_{val}'] = (dataframe['high'].rolling(val).max() - dataframe['low'].rolling(val).min()) / dataframe['low'].rolling(val).min()
        # else:
        #     dataframe[f'perchg_{self.perchg_roll1_entry}'] = (dataframe['high'].rolling(self.perchg_roll1_entry).max() - dataframe['low'].rolling(self.perchg_roll1_entry).min()) / dataframe['low'].rolling(self.perchg_roll1_entry).min()
        #     dataframe[f'perchg_{self.perchg_roll2_entry}'] = (dataframe['high'].rolling(self.perchg_roll2_entry).max() - dataframe['low'].rolling(self.perchg_roll2_entry).min()) / dataframe['low'].rolling(self.perchg_roll2_entry).min()
        #     dataframe[f'perchg_{self.perchg_roll3_entry}'] = (dataframe['high'].rolling(self.perchg_roll3_entry).max() - dataframe['low'].rolling(self.perchg_roll3_entry).min()) / dataframe['low'].rolling(self.perchg_roll3_entry).min()

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:

        dataframe.loc[
            (
                (dataframe["rsi_fast"] < self.rsifast_entry)
                & (dataframe["close"] < (dataframe[f"ma_entry_{self.base_nb_candles_entry}"] * self.low_offset))
                & (dataframe["EWO"] > self.ewo_high)
                & (dataframe["rsi"] < self.rsi_entry)
                & (dataframe["volume"] > 0)
                & (
                    dataframe["close"]
                    < (dataframe[f"ma_exit_{self.base_nb_candles_exitb}"] * self.high_offset)
                )
                # & (dataframe[f'perchg_{self.perchg_roll1_entry}'] < self.perchg_tres1_entry)
            ),
            ["enter_long", "entry_tag"],
        ] = (1, "ewo1")

        dataframe.loc[
            (
                (dataframe["rsi_fast"] < self.rsifast2_entry)
                & (
                    dataframe["close"]
                    < (dataframe[f"ma_entry_{self.base_nb_candles_entry2}"] * self.low_offset_2)
                )
                & (dataframe["EWO"] > self.ewo_high_2)
                & (dataframe["rsi"] < self.rsi_entry2)
                & (dataframe["volume"] > 0)
                & (
                    dataframe["close"]
                    < (dataframe[f"ma_exit_{self.base_nb_candles_exitb2}"] * self.high_offset2)
                )  # &
                # (dataframe[f'perchg_{self.perchg_roll2_entry}'] < self.perchg_tres2_entry)
            ),
            ["enter_long", "entry_tag"],
        ] = (1, "ewo2")

        dataframe.loc[
            (
                (dataframe["rsi_fast"] < self.rsifast3_entry)
                & (
                    dataframe["close"]
                    < (dataframe[f"ma_entry_{self.base_nb_candles_entry3}"] * self.low_offset)
                )
                & (dataframe["EWO"] < self.ewo_low)
                & (dataframe["volume"] > 0)
                & (
                    dataframe["close"]
                    < (dataframe[f"ma_exit_{self.base_nb_candles_exitb3}"] * self.high_offset3)
                )  # &
                # (dataframe[f'perchg_{self.perchg_roll3_entry}'] < self.perchg_tres3_entry)
            ),
            ["enter_long", "entry_tag"],
        ] = (1, "ewolow")

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        conditions = []

        conditions.append(
            (
                (dataframe["close"] > dataframe["sma_9"])
                & (
                    dataframe["close"]
                    > (dataframe[f"ma_exit_{self.base_nb_candles_exit}"] * self.high_offset_2)
                )
                & (dataframe["rsi"] > self.rsi_exit)
                & (dataframe["volume"] > 0)
                & (dataframe["rsi_fast"] > dataframe["rsi_slow"])
            )
            | (
                (dataframe["close"] < dataframe["hma_50"])
                & (
                    dataframe["close"]
                    > (dataframe[f"ma_exit_{self.base_nb_candles_exit2}"] * self.high_offset_exit)
                )
                & (dataframe["volume"] > 0)
                & (dataframe["rsi_fast"] > dataframe["rsi_slow"])
            )
        )

        if conditions:
            dataframe.loc[reduce(lambda x, y: x | y, conditions), "exit_long"] = 1

        return dataframe
