import MetaTrader5 as mt5
import pandas as pd
import numpy as np
import time
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

class ForexTradingBot:
    def __init__(self):
        self.symbols = []
        self.positions = {}
        self.balance = 0
        self.equity = 0
        
    def initialize_mt5(self):
        """Initialize MT5 connection"""
        if not mt5.initialize():
            print("MT5 initialization failed")
            return False
        print("MT5 initialized successfully")
        return True
    
    def get_trading_symbols(self):
        """Get all available trading symbols"""
        symbols = mt5.symbols_get()
        forex_pairs = [s.name for s in symbols if 'USD' in s.name or 'EUR' in s.name or 'GBP' in s.name or 'JPY' in s.name]
        self.symbols = forex_pairs[:20]  # Limit to top 20 pairs
        return self.symbols
    
    def get_account_info(self):
        """Get account information"""
        account_info = mt5.account_info()
        if account_info:
            self.balance = account_info.balance
            self.equity = account_info.equity
            return {
                'balance': account_info.balance,
                'equity': account_info.equity,
                'margin': account_info.margin,
                'free_margin': account_info.free_margin
            }
        return None
    
    def get_historical_data(self, symbol, timeframe=mt5.TIMEFRAME_M15, periods=100):
        """Get historical price data"""
        rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, periods)
        if rates is not None:
            df = pd.DataFrame(rates)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            return df
        return None
    
    def calculate_indicators(self, df):
        """Calculate technical indicators"""
        # Moving Averages
        df['ma_fast'] = df['close'].rolling(window=10).mean()
        df['ma_slow'] = df['close'].rolling(window=30).mean()
        
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD
        exp1 = df['close'].ewm(span=12).mean()
        exp2 = df['close'].ewm(span=26).mean()
        df['macd'] = exp1 - exp2
        df['signal'] = df['macd'].ewm(span=9).mean()
        
        # Bollinger Bands
        df['bb_middle'] = df['close'].rolling(window=20).mean()
        bb_std = df['close'].rolling(window=20).std()
        df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
        df['bb_lower'] = df['bb_middle'] - (bb_std * 2)
        
        return df
    
    def analyze_market_sentiment(self, symbol):
        """Basic market sentiment analysis"""
        # This would typically integrate with news APIs
        # For now, we'll use technical analysis as proxy
        return "neutral"
    
    def should_open_position(self, symbol, df):
        """Determine if we should open a position"""
        if len(df) < 30:
            return None
            
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        # Simple moving average crossover strategy
        if latest['ma_fast'] > latest['ma_slow'] and prev['ma_fast'] <= prev['ma_slow']:
            if latest['rsi'] < 70:  # Not overbought
                return "BUY"
        
        elif latest['ma_fast'] < latest['ma_slow'] and prev['ma_fast'] >= prev['ma_slow']:
            if latest['rsi'] > 30:  # Not oversold
                return "SELL"
                
        return None
    
    def calculate_position_size(self, symbol, risk_percent=0.02):
        """Calculate appropriate position size"""
        account_info = self.get_account_info()
        if not account_info:
            return 0.01
            
        risk_amount = account_info['balance'] * risk_percent
        # Simplified position sizing - would need symbol-specific lot sizes
        return round(risk_amount / 1000, 2)  # Basic calculation
    
    def open_position(self, symbol, order_type, volume=0.01, sl_points=100, tp_points=200):
        """Open a trading position"""
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            return False
            
        if not symbol_info.trade_allowed:
            return False
            
        price = mt5.symbol_info_tick(symbol).ask if order_type == "BUY" else mt5.symbol_info_tick(symbol).bid
        deviation = 20
        
        if order_type == "BUY":
            sl_price = price - sl_points * symbol_info.point
            tp_price = price + tp_points * symbol_info.point
        else:
            sl_price = price + sl_points * symbol_info.point
            tp_price = price - tp_points * symbol_info.point
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": mt5.ORDER_TYPE_BUY if order_type == "BUY" else mt5.ORDER_TYPE_SELL,
            "price": price,
            "sl": sl_price,
            "tp": tp_price,
            "deviation": deviation,
            "magic": 234000,
            "comment": f"Auto {order_type}",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        result = mt5.order_send(request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"Order failed: {result.retcode}")
            return False
            
        print(f"Position opened: {order_type} {symbol} at {price}")
        return True
    
    def close_all_positions(self):
        """Close all open positions"""
        positions = mt5.positions_get()
        if positions is None or len(positions) == 0:
            return
            
        for position in positions:
            symbol = position.symbol
            ticket = position.ticket
            order_type = mt5.ORDER_TYPE_SELL if position.type == mt5.POSITION_TYPE_BUY else mt5.ORDER_TYPE_BUY
            
            price = mt5.symbol_info_tick(symbol).bid if position.type == mt5.POSITION_TYPE_BUY else mt5.symbol_info_tick(symbol).ask
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": position.volume,
                "type": order_type,
                "position": ticket,
                "price": price,
                "deviation": 20,
                "magic": 234000,
                "comment": "Auto close",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            result = mt5.order_send(request)
            if result.retcode == mt5.TRADE_RETCODE_DONE:
                print(f"Position closed: {ticket}")
    
    def run_strategy(self):
        """Main trading strategy execution"""
        print("Starting Forex Trading Bot...")
        
        if not self.initialize_mt5():
            return
            
        symbols = self.get_trading_symbols()
        print(f"Monitoring {len(symbols)} symbols")
        
        while True:
            try:
                # Get account info
                account_info = self.get_account_info()
                if account_info:
                    print(f"Balance: ${account_info['balance']:.2f}, Equity: ${account_info['equity']:.2f}")
                
                # Check each symbol
                for symbol in symbols:
                    if not mt5.symbol_select(symbol, True):
                        continue
                        
                    # Get data and calculate indicators
                    df = self.get_historical_data(symbol)
                    if df is not None and len(df) > 0:
                        df = self.calculate_indicators(df)
                        
                        # Check for trade signals
                        signal = self.should_open_position(symbol, df)
                        if signal:
                            # Check if we already have a position in this symbol
                            positions = mt5.positions_get(symbol=symbol)
                            if positions is None or len(positions) == 0:
                                volume = self.calculate_position_size(symbol)
                                if volume > 0:
                                    self.open_position(symbol, signal, volume)
                
                # Wait before next cycle
                time.sleep(60)  # Check every minute
                
            except Exception as e:
                print(f"Error in trading loop: {e}")
                time.sleep(60)

# Usage example
if __name__ == "__main__":
    bot = ForexTradingBot()
    
    try:
        bot.run_strategy()
    except KeyboardInterrupt:
        print("Bot stopped by user")
        bot.close_all_positions()
    finally:
        mt5.shutdown()
