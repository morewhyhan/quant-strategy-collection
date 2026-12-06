from freqtrade.strategy import IStrategy
from pandas import DataFrame
import talib.abstract as ta


class VPA80(IStrategy):
    """
    VPA80
    Volume Price Action strategy
    Timeframe: 5m
    Entry score: >= 80/100
    Supports LONG and SHORT
    """

    INTERFACE_VERSION = 3

    timeframe = "5m"
    can_short = True

    startup_candle_count = 200

    stoploss = -0.03

    minimal_roi = {
        "0": 100.0
    }

    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False

    def populate_indicators(
        self,
        dataframe: DataFrame,
        metadata: dict
    ) -> DataFrame:

        # =========================
        # EMA TREND
        # =========================

        dataframe["ema20"] = ta.EMA(
            dataframe,
            timeperiod=20
        )

        dataframe["ema50"] = ta.EMA(
            dataframe,
            timeperiod=50
        )

        dataframe["ema200"] = ta.EMA(
            dataframe,
            timeperiod=200
        )

        # =========================
        # MOMENTUM
        # =========================

        dataframe["rsi"] = ta.RSI(
            dataframe,
            timeperiod=14
        )

        dataframe["adx"] = ta.ADX(
            dataframe,
            timeperiod=14
        )

        dataframe["mfi"] = ta.MFI(
            dataframe,
            timeperiod=14
        )

        dataframe["atr"] = ta.ATR(
            dataframe,
            timeperiod=14
        )

        # =========================
        # VOLUME
        # =========================

        dataframe["vol_sma20"] = (
            dataframe["volume"]
            .rolling(20)
            .mean()
        )

        dataframe["vol_ratio"] = (
            dataframe["volume"]
            / dataframe["vol_sma20"].replace(0, float("nan"))
        )

        # =========================
        # PRICE ACTION
        # =========================

        candle_range = (
            dataframe["high"] - dataframe["low"]
        ).replace(0, float("nan"))

        body = (
            dataframe["close"] - dataframe["open"]
        ).abs()

        dataframe["body_ratio"] = (
            body / candle_range
        )

        dataframe["close_position"] = (
            (dataframe["close"] - dataframe["low"])
            / candle_range
        )

        dataframe["bull_body"] = (
            dataframe["close"] > dataframe["open"]
        )

        dataframe["bear_body"] = (
            dataframe["close"] < dataframe["open"]
        )

        # =========================
        # EMA SLOPE
        # =========================

        dataframe["ema20_up"] = (
            dataframe["ema20"]
            > dataframe["ema20"].shift(3)
        )

        dataframe["ema50_up"] = (
            dataframe["ema50"]
            > dataframe["ema50"].shift(3)
        )

        dataframe["ema20_down"] = (
            dataframe["ema20"]
            < dataframe["ema20"].shift(3)
        )

        dataframe["ema50_down"] = (
            dataframe["ema50"]
            < dataframe["ema50"].shift(3)
        )

        # =========================
        # SCORE
        # =========================

        dataframe["long_score"] = 0.0
        dataframe["short_score"] = 0.0

        # ==================================================
        # LONG SCORE
        # ==================================================

        # TREND - 25

        dataframe["long_score"] += (
            (dataframe["ema20"] > dataframe["ema50"])
            .astype(int) * 10
        )

        dataframe["long_score"] += (
            (dataframe["close"] > dataframe["ema20"])
            .astype(int) * 5
        )

        dataframe["long_score"] += (
            dataframe["ema20_up"].astype(int) * 5
        )

        dataframe["long_score"] += (
            dataframe["ema50_up"].astype(int) * 5
        )

        # VOLUME - 20

        dataframe["long_score"] += (
            (dataframe["vol_ratio"] >= 1.20)
            .astype(int) * 10
        )

        dataframe["long_score"] += (
            (dataframe["vol_ratio"] >= 1.80)
            .astype(int) * 10
        )

        # VPA - 25

        dataframe["long_score"] += (
            dataframe["bull_body"].astype(int) * 5
        )

        dataframe["long_score"] += (
            (dataframe["body_ratio"] >= 0.50)
            .astype(int) * 10
        )

        dataframe["long_score"] += (
            (dataframe["close_position"] >= 0.70)
            .astype(int) * 10
        )

        # MOMENTUM - 20

        dataframe["long_score"] += (
            (
                (dataframe["rsi"] >= 52)
                &
                (dataframe["rsi"] <= 70)
            )
            .astype(int) * 10
        )

        dataframe["long_score"] += (
            (dataframe["adx"] >= 20)
            .astype(int) * 10
        )

        # ==================================================
        # SHORT SCORE
        # ==================================================

        # TREND - 25

        dataframe["short_score"] += (
            (dataframe["ema20"] < dataframe["ema50"])
            .astype(int) * 10
        )

        dataframe["short_score"] += (
            (dataframe["close"] < dataframe["ema20"])
            .astype(int) * 5
        )

        dataframe["short_score"] += (
            dataframe["ema20_down"].astype(int) * 5
        )

        dataframe["short_score"] += (
            dataframe["ema50_down"].astype(int) * 5
        )

        # VOLUME - 20

        dataframe["short_score"] += (
            (dataframe["vol_ratio"] >= 1.20)
            .astype(int) * 10
        )

        dataframe["short_score"] += (
            (dataframe["vol_ratio"] >= 1.80)
            .astype(int) * 10
        )

        # VPA - 25

        dataframe["short_score"] += (
            dataframe["bear_body"].astype(int) * 5
        )

        dataframe["short_score"] += (
            (dataframe["body_ratio"] >= 0.50)
            .astype(int) * 10
        )

        dataframe["short_score"] += (
            (dataframe["close_position"] <= 0.30)
            .astype(int) * 10
        )

        # MOMENTUM - 20

        dataframe["short_score"] += (
            (
                (dataframe["rsi"] >= 30)
                &
                (dataframe["rsi"] <= 48)
            )
            .astype(int) * 10
        )

        dataframe["short_score"] += (
            (dataframe["adx"] >= 20)
            .astype(int) * 10
        )

        return dataframe

    # ======================================================
    # ENTRY
    # ======================================================

    def populate_entry_trend(
        self,
        dataframe: DataFrame,
        metadata: dict
    ) -> DataFrame:

        dataframe["enter_long"] = 0
        dataframe["enter_short"] = 0
        dataframe["enter_tag"] = ""

        valid_volume = dataframe["volume"] > 0

        # =========================
        # LONG >= 80
        # =========================

        long_condition = (
            valid_volume
            &
            (dataframe["long_score"] >= 80)
            &
            (dataframe["ema20"] > dataframe["ema50"])
            &
            (dataframe["close"] > dataframe["ema20"])
            &
            (dataframe["rsi"] < 72)
        )

        dataframe.loc[
            long_condition,
            "enter_long"
        ] = 1

        dataframe.loc[
            long_condition,
            "enter_tag"
        ] = (
            "VPA80_LONG_"
            + dataframe.loc[
                long_condition,
                "long_score"
            ]
            .round()
            .astype(int)
            .astype(str)
        )

        # =========================
        # SHORT >= 80
        # =========================

        short_condition = (
            valid_volume
            &
            (dataframe["short_score"] >= 80)
            &
            (dataframe["ema20"] < dataframe["ema50"])
            &
            (dataframe["close"] < dataframe["ema20"])
            &
            (dataframe["rsi"] > 28)
        )

        dataframe.loc[
            short_condition,
            "enter_short"
        ] = 1

        dataframe.loc[
            short_condition,
            "enter_tag"
        ] = (
            "VPA80_SHORT_"
            + dataframe.loc[
                short_condition,
                "short_score"
            ]
            .round()
            .astype(int)
            .astype(str)
        )

        return dataframe

    # ======================================================
    # EXIT
    # ======================================================

    def populate_exit_trend(
        self,
        dataframe: DataFrame,
        metadata: dict
    ) -> DataFrame:

        dataframe["exit_long"] = 0
        dataframe["exit_short"] = 0
        dataframe["exit_tag"] = ""

        # =========================
        # LONG EXIT
        # =========================

        exit_long = (
            (
                (dataframe["close"] < dataframe["ema20"])
                &
                (dataframe["rsi"] < 48)
            )
            |
            (
                (dataframe["rsi"] > 75)
                &
                (
                    dataframe["close"]
                    < dataframe["close"].shift(1)
                )
            )
            |
            (
                dataframe["bear_body"]
                &
                (dataframe["body_ratio"] >= 0.60)
                &
                (dataframe["close_position"] <= 0.30)
                &
                (dataframe["vol_ratio"] >= 1.50)
            )
        )

        dataframe.loc[
            exit_long,
            "exit_long"
        ] = 1

        dataframe.loc[
            exit_long,
            "exit_tag"
        ] = "VPA80_LONG_EXIT"

        # =========================
        # SHORT EXIT
        # =========================

        exit_short = (
            (
                (dataframe["close"] > dataframe["ema20"])
                &
                (dataframe["rsi"] > 52)
            )
            |
            (
                (dataframe["rsi"] < 25)
                &
                (
                    dataframe["close"]
                    > dataframe["close"].shift(1)
                )
            )
            |
            (
                dataframe["bull_body"]
                &
                (dataframe["body_ratio"] >= 0.60)
                &
                (dataframe["close_position"] >= 0.70)
                &
                (dataframe["vol_ratio"] >= 1.50)
            )
        )

        dataframe.loc[
            exit_short,
            "exit_short"
        ] = 1

        dataframe.loc[
            exit_short,
            "exit_tag"
        ] = "VPA80_SHORT_EXIT"

        return dataframe
