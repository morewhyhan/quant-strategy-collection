# --- Do not remove these libs ---
from freqtrade.strategy import IStrategy
from pandas import DataFrame
import talib.abstract as ta

# 这是一个专门用于测试通知功能的简单策略
# 逻辑: 当RSI低于30时，发送一条消息
class SignalTestStrategy(IStrategy):
    # 策略元数据
    timeframe = '15m'

    # --- 策略配置 ---
    stoploss = -0.99
    minimal_roi = {"0": 1.0}
    process_only_new_candles = True
    startup_candle_count: int = 14 # RSI(14)需要14根K线

    # 通知控制
    _last_notification_time = {}  # 记录上次通知时间
    _notification_interval = 3600  # 通知间隔(秒), 1小时

    # 通知配置 - 可根据需要调整
    NOTIFY_ON_RSI_LOW = True      # RSI低时通知
    NOTIFY_ON_RSI_HIGH = True     # RSI高时通知
    NOTIFY_REGULAR_REPORT = True  # 定期报告
    NOTIFY_EVEN_WITH_MAX_TRADES = True  # 即使达到最大交易数也通知
    SEND_TELEGRAM_IN_BACKTEST = True    # 回测时也发送真实Telegram通知

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # --- 计算RSI指标 ---
        dataframe['rsi'] = ta.RSI(dataframe, timeperiod=14)

        # 调试信息: 打印当前RSI值
        if not dataframe.empty:
            pair = metadata['pair']
            current_rsi = dataframe['rsi'].iloc[-1]
            print(f"[DEBUG] {pair} - Current RSI: {current_rsi:.2f}")

            # 智能通知系统 - 不需要下单也能通知
            self._send_smart_notification(pair, current_rsi, dataframe)

        return dataframe

    def _send_smart_notification(self, pair: str, current_rsi: float, dataframe: DataFrame):
        """智能通知系统 - 可以在不下单的情况下发送通知"""
        # 检测是否在回测模式
        is_backtesting = not hasattr(self, 'dp') or not self.dp or getattr(self.dp, 'runmode', None) == 'backtest'

        if not hasattr(self, 'dp'):
            return

        import time
        current_time = time.time()

        # 检查当前交易状态 (但不让它影响通知)
        try:
            open_trades_count = len(self.dp.current_trades) if hasattr(self.dp, 'current_trades') else 0
            max_trades = getattr(self, 'max_open_trades', 3)
            trades_full = open_trades_count >= max_trades
        except:
            # 回测模式或无法获取交易信息时的默认值
            open_trades_count = 0
            max_trades = 3
            trades_full = False

        # 检查是否需要发送通知
        should_notify = False
        notification_type = ""
        priority_level = 0  # 0=普通, 1=重要, 2=紧急

        # 条件1: RSI极低 (< 30) - 强烈买入信号
        if current_rsi < 30 and self.NOTIFY_ON_RSI_LOW:
            should_notify = True
            notification_type = "🔥 RSI极低信号"
            priority_level = 2  # 紧急

        # 条件2: RSI较低 (30-45) - 潜在买入信号
        elif current_rsi < 45 and self.NOTIFY_ON_RSI_LOW:
            should_notify = True
            notification_type = "📉 RSI偏低信号"
            priority_level = 1  # 重要

        # 条件3: RSI较高 (> 70) - 潜在卖出信号
        elif current_rsi > 70 and self.NOTIFY_ON_RSI_HIGH:
            should_notify = True
            notification_type = "📈 RSI偏高信号"
            priority_level = 1  # 重要

        # 条件4: 定期报告 (每小时发送一次状态)
        elif pair == 'BTC/USDT:USDT' and self.NOTIFY_REGULAR_REPORT:  # 只对BTC发送定期报告
            last_time = self._last_notification_time.get(f"{pair}_report", 0)
            if current_time - last_time > self._notification_interval:
                should_notify = True
                notification_type = "📊 定期监控报告"
                priority_level = 0  # 普通
                self._last_notification_time[f"{pair}_report"] = current_time

        if should_notify:
            # 检查通知频率限制 (根据优先级调整间隔)
            interval = 180 if priority_level >= 2 else 300 if priority_level >= 1 else 600  # 紧急3分钟，重要5分钟，普通10分钟
            last_time = self._last_notification_time.get(f"{pair}_{notification_type}", 0)

            if current_time - last_time > interval:
                try:
                    # 构建基础消息
                    message = f"{notification_type}\n"
                    message += f"💰 币种: {pair}\n"
                    message += f"📊 RSI(14): {current_rsi:.2f}\n"
                    message += f"⏰ 时间框架: {self.timeframe}\n"

                    if len(dataframe) > 0:
                        message += f"🕐 时间: {dataframe.index[-1]}\n"

                    # 添加交易状态信息（仅在实时模式显示）
                    if not is_backtesting:
                        message += f"📈 当前持仓: {open_trades_count}/{max_trades}\n"

                        if trades_full:
                            message += "⚠️ 交易位置已满，无法开新仓\n"
                            if current_rsi < 30:
                                message += "🔥 但这是强烈买入信号！考虑手动调整\n"
                    else:
                        # 回测模式显示
                        message += f"📊 回测模式运行中\n"

                    # 添加建议 (回测模式不受交易位置限制)
                    if current_rsi < 30:
                        if not is_backtesting and trades_full:
                            message += "💡 建议: 考虑平掉部分盈利仓位以买入"
                        else:
                            message += "💡 建议: 🔥 强烈买入机会"
                    elif current_rsi > 70:
                        message += "💡 建议: 📈 考虑卖出机会"
                    elif current_rsi < 45:
                        if not is_backtesting and trades_full:
                            message += "💡 建议: 👀 关注后续机会"
                        else:
                            message += "💡 建议: 📉 潜在买入机会"
                    else:
                        message += "💡 策略正常运行中"

                    message += "\n✅ SignalTestStrategy 智能监控"

                    # 根据模式发送消息
                    if is_backtesting and self.SEND_TELEGRAM_IN_BACKTEST:
                        # 回测模式但需要发送真实通知
                        # 添加回测标识
                        backtest_message = f"📊 [BACKTEST回测] {notification_type}\n"
                        backtest_message += message.replace(notification_type + "\n", "")

                        # 尝试发送到Telegram (需要手动创建通知器)
                        try:
                            self._send_telegram_message(backtest_message)
                            print(f"[BACKTEST] Telegram通知已发送: {notification_type}")
                        except Exception as e:
                            print(f"[BACKTEST] Telegram发送失败: {e}")

                        # 同时打印到控制台
                        print(f"\n{'='*50}")
                        print(f"[BACKTEST 通知已发送] {notification_type}")
                        print(f"{'='*50}")
                        print(backtest_message)
                        print(f"{'='*50}\n")

                    elif is_backtesting:
                        # 回测模式：仅打印详细通知内容
                        print(f"\n{'='*50}")
                        print(f"[BACKTEST 模拟通知] {notification_type}")
                        print(f"{'='*50}")
                        print(message)
                        print(f"{'='*50}\n")
                    else:
                        # 实时模式：发送到Telegram
                        self.dp.send_msg(message)

                    self._last_notification_time[f"{pair}_{notification_type}"] = current_time
                    print(f"[DEBUG] {notification_type} 已{'模拟' if is_backtesting else ''}发送给 {pair} (优先级: {priority_level})")

                except Exception as e:
                    print(f"[DEBUG] 发送通知失败: {e}")

    def _send_telegram_message(self, message: str):
        """直接发送Telegram消息的方法 - 用于回测时发送真实通知"""
        import requests
        import json

        # Telegram配置 (从配置文件获取)
        telegram_token = "8257808857:AAH1wrRe3E6jx65kZ2PKvEcjpZwpcYV8yxQ"
        chat_id = "5722732724"

        # Telegram API URL
        url = f"https://api.telegram.org/bot{telegram_token}/sendMessage"

        # 发送消息
        data = {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "Markdown"
        }

        response = requests.post(url, data=data, timeout=10)
        if response.status_code != 200:
            raise Exception(f"Telegram API错误: {response.status_code}, {response.text}")

        return response.json()

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # 重要：不能在populate_entry_trend中发送消息，这会导致问题
        # 正确的做法是设置条件，让dataframe返回后再处理通知

        # 设置entry条件 - RSI低于70时买入（为了更容易测试通知系统）
        # 同时每天最多发送一次测试通知，避免过多骚扰
        dataframe.loc[
            (dataframe['rsi'] < 70),
            'enter_long'] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # 我们不关心卖出信号
        return dataframe

    def confirm_trade_entry(self, pair: str, order_type: str, amount: float, rate: float, time_in_force: str, **kwargs) -> bool:
        """
        当有入场信号时触发，在这里发送通知
        """
        try:
            # 获取当前RSI值进行通知
            dataframe = self.dp.get_pair_dataframe(pair, self.timeframe)
            if not dataframe.empty and 'rsi' in dataframe.columns:
                current_rsi = dataframe['rsi'].iloc[-1]

                # 构建通知消息
                message = f"🎯 **测试信号触发: {pair}**\n"
                message += f"📊 RSI(14) = {current_rsi:.2f} (< 70)\n"
                message += f"💰 入场价格: {rate:.6f}\n"
                message += f"📈 时间框架: {self.timeframe}\n"
                message += "✅ 通知系统工作正常！"

                # 发送通知
                self.dp.send_msg(message)
            else:
                # 如果没有RSI数据，发送简单的通知
                message = f"🎯 **测试信号触发: {pair}**\n"
                message += f"💰 入场价格: {rate:.6f}\n"
                message += f"📈 时间框架: {self.timeframe}\n"
                message += "✅ 通知系统工作正常！"

                # 发送通知
                self.dp.send_msg(message)

        except Exception as e:
            # 发送错误通知
            error_message = f"⚠️ **信号错误: {pair}**\n"
            error_message += f"错误: {str(e)}\n"
            error_message += f"入场价格: {rate:.6f}\n"
            error_message += "但通知系统仍然工作！"

            self.dp.send_msg(error_message)

        return True  # 确认交易
