# pragma pylint: disable=missing-docstring, invalid-name, pointless-string-statement
# flake8: noqa: F401
# isort: skip_file
# --- Do not remove these libs ---
import numpy as np
import pandas as pd
from pandas import DataFrame

from freqtrade.strategy import (BooleanParameter, CategoricalParameter, DecimalParameter,
                                IStrategy, IntParameter)

import sys
import os
import talib.abstract as ta
import freqtrade.vendor.qtpylib.indicators as qtpylib

# Memasukkan folder user_data ke dalam sistem path agar bisa memanggil callbacks
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
try:
    from callbacks import db_logger
except ImportError:
    db_logger = None


class MyMACDStrategy(IStrategy):
    """
    MyMACDStrategy
    
    Diadaptasi dari: quant-trading/MACD Oscillator backtest.py
    Logika asli menggunakan 2 Simple Moving Average (SMA) crossover (ma1 dan ma2).
    """

    # Interface version
    INTERFACE_VERSION = 3

    # Tentukan ROI minimum (misal: ambil untung jika sudah profit 5% tanpa batas waktu)
    minimal_roi = {
        "0": 0.05
    }

    # Stoploss (misal: stoploss di -10%)
    stoploss = -0.10

    # Optimal timeframe yang disarankan quant-trading adalah timeframe pendek/menengah
    timeframe = '5m'

    # Kita biarkan can_short = False (hanya trading spot/long)
    can_short = False

    # Optimizable Parameters (berdasarkan rekomendasi quant-trading: 12 dan 26 atau 10 dan 21)
    # Di quant-trading: ma1 = short, ma2 = long
    ma1_length = IntParameter(10, 20, default=12, space='buy')
    ma2_length = IntParameter(21, 35, default=26, space='buy')

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Menghitung indikator teknikal berdasarkan logika quant-trading.
        """
        # Menghitung MA1 (Short Moving Average) menggunakan ta.SMA
        dataframe['ma1'] = ta.SMA(dataframe, timeperiod=self.ma1_length.value)
        
        # Menghitung MA2 (Long Moving Average) menggunakan ta.SMA
        dataframe['ma2'] = ta.SMA(dataframe, timeperiod=self.ma2_length.value)

        # Oscillator / Histogram (Selisih antara MA1 dan MA2)
        dataframe['oscillator'] = dataframe['ma1'] - dataframe['ma2']

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Sinyal Masuk (Buy/Long)
        Di quant-trading: Masuk ketika short MA (ma1) memotong long MA (ma2) ke atas.
        """
        dataframe.loc[
            (
                (qtpylib.crossed_above(dataframe['ma1'], dataframe['ma2'])) &
                (dataframe['volume'] > 0)  # Pastikan ada volume trading
            ),
            'enter_long'] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Sinyal Keluar (Sell/Exit)
        Di quant-trading: Keluar ketika short MA (ma1) memotong long MA (ma2) ke bawah.
        """
        dataframe.loc[
            (
                (qtpylib.crossed_below(dataframe['ma1'], dataframe['ma2'])) &
                (dataframe['volume'] > 0)
            ),
            'exit_long'] = 1

        return dataframe

    def bot_loop_start(self, **kwargs) -> None:
        """Dipanggil setiap kali bot menyelesaikan satu putaran loop (Heartbeat)."""
        if db_logger:
            db_logger.log_heartbeat()

    def order_filled(self, pair: str, trade, order, current_time, **kwargs) -> None:
        """Dipanggil setiap kali order transaksi (Buy/Sell) berhasil dieksekusi oleh bursa."""
        if not db_logger:
            return
            
        direction = "BUY" if order.get('side') == 'buy' else "SELL"
        
        # Ekstrak data profit jika ini adalah penutupan transaksi (SELL)
        profit_abs = 0.0
        profit_pct = 0.0
        exit_price = None
        
        if direction == "SELL":
            exit_price = trade.close_rate
            try:
                # Menghitung profit murni
                profit_abs = trade.calc_profit_ratio() * trade.stake_amount
                profit_pct = trade.calc_profit_ratio() * 100
            except:
                pass
                
        db_logger.log_trade(
            trade_id=trade.id,
            pair=trade.pair,
            direction=direction,
            entry_price=trade.open_rate,
            exit_price=exit_price,
            profit_abs=profit_abs,
            profit_pct=profit_pct
        )
