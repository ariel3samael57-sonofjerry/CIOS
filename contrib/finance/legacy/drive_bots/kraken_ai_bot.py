#pip install ccxt pandas numpy textblob scikit-learn requests

import ccxt
import pandas as pd
import numpy as np
import time
import logging
from datetime import datetime
from textblob import TextBlob
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

# Setup Logging
logging.basicConfig(
    filename='trading_bot.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
console = logging.StreamHandler()
console.setLevel(logging.INFO)
logging.getLogger('').addHandler(console)

class KrakenAIBot:
    def __init__(self, api_key, api_secret, sandbox=False):
        """Initializes the Kraken exchange connection and AI parameters."""
        self.exchange = ccxt.kraken({
            'apiKey': api_key,
            'secret': api_secret,
            'enableRateLimit': True,
        })
        if sandbox:
            self.exchange.set_sandbox_mode(True)
            
        # Kraken standard tier fee is roughly 0.26% taker / 0.16% maker. 
        # We use 0.30% to strictly account for slippage and fees on small capital.
        self.estimated_fee_rate = 0.0030 
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.is_model_trained = False

    def fetch_all_tradable_pairs(self):
        """Fetches all active crypto/USD or crypto/EUR pairs on Kraken."""
        try:
            self.exchange.load_markets()
            # Filter for spot pairs ending in USD or USDT suitable for small capital
            pairs = [
                symbol for symbol, market in self.exchange.markets.items() 
                if (symbol.endswith('/USD') or symbol.endswith('/USDT')) and market['spot']
            ]
            logging.info(f"Loaded {len(pairs)} tradable pairs from Kraken.")
            return pairs
        except Exception as e:
            logging.error(f"Error loading markets: {e}")
            return []

    def fetch_market_data(self, symbol, timeframe='1h', limit=100):
        """Fetches OHLCV data for a specific pair."""
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except Exception as e:
            logging.error(f"Error fetching data for {symbol}: {e}")
            return None

    def calculate_technical_indicators(self, df):
        """Calculates core technical indicators (RSI, EMA, MACD, Volatility)."""
        # RSI (14)
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))

        # Moving Averages
        df['ema_12'] = df['close'].ewm(span=12, adjust=False).mean()
        df['ema_26'] = df['close'].ewm(span=26, adjust=False).mean()
        df['macd'] = df['ema_12'] - df['ema_26']

        # Volatility
        df['volatility'] = df['high'] - df['low']
        
        return df.dropna()

    def fetch_news_sentiment(self, symbol):
        """
        Placeholder for News & Market Sentiment Engine.
        In production, integrate NewsAPI, Twitter/X API, or CryptoPanic API.
        """
        base_currency = symbol.split('/')[0]
        
        # Simulated live news headlines fetching
        simulated_headlines = [
            f"{base_currency} adoption grows rapidly in decentralized finance.",
            f"Market analysts predict bullish momentum for {base_currency}.",
            f"Regulatory scrutiny causes minor hesitation in {base_currency} markets."
        ]
        
        sentiment_scores = []
        for headline in simulated_headlines:
            analysis = TextBlob(headline)
            sentiment_scores.append(analysis.sentiment.polarity)
            
        avg_sentiment = np.mean(sentiment_scores)
        return avg_sentiment # Returns a float between -1.0 and 1.0

    def train_adaptive_ai(self, historical_data_dict):
        """
        Adaptively trains an ML model using multi-pair data, 
        learning patterns that lead to profitable trades after fees.
        """
        X_all, y_all = [], []

        for symbol, df in historical_data_dict.items():
            if df is None or len(df) < 30:
                continue
            
            df = self.calculate_technical_indicators(df)
            
            # Define target: Did the price increase by more than the round-trip fee in the next 3 candles?
            future_return = df['close'].shift(-3) / df['close'] - 1
            df['target'] = np.where(future_return > (self.estimated_fee_rate * 2), 1, 0)
            
            df = df.dropna()
            features = df[['rsi', 'macd', 'volatility', 'volume']].values
            target = df['target'].values

            for f, t in zip(features, target):
                X_all.append(f)
                y_all.append(t)

        if len(X_all) > 50:
            X = np.array(X_all)
            y = np.array(y_all)
            
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            self.model.fit(X_train, y_train)
            self.is_model_trained = True
            score = self.model.score(X_test, y_test)
            logging.info(f"AI Model retrained successfully. Test Accuracy: {score:.2f}")
        else:
            logging.warning("Not enough data to train AI model effectively.")

    def scan_and_rank_pairs(self, pairs):
        """Scans all pairs, applies technicals + sentiment, and ranks the best opportunities."""
        scored_opportunities = []
        historical_data_cache = {}

        for symbol in pairs:
            df = self.fetch_market_data(symbol)
            if df is None:
                continue
            
            historical_data_cache[symbol] = df
            df = self.calculate_technical_indicators(df)
            
            if df.empty:
                continue

            latest = df.iloc[-1]
            sentiment = self.fetch_news_sentiment(symbol)

            # AI Prediction if model is trained
            ai_prediction_prob = 0.5
            if self.is_model_trained:
                current_features = np.array([[latest['rsi'], latest['macd'], latest['volatility'], latest['volume']]])
                ai_prediction_prob = self.model.predict_proba(current_features)[0][1] # Probability of upward move

            # Composite Score Strategy: AI Confidence (40%) + Momentum/RSI (30%) + Sentiment (30%)
            rsi_score = 1.0 if latest['rsi'] < 40 else (0.0 if latest['rsi'] > 70 else 0.5) # Prefer oversold/neutral
            sentiment_normalized = (sentiment + 1) / 2 # Scale -1..1 to 0..1
            
            composite_score = (ai_prediction_prob * 0.4) + (rsi_score * 0.3) + (sentiment_normalized * 0.3)

            scored_opportunities.append({
                'symbol': symbol,
                'score': composite_score,
                'price': latest['close'],
                'ai_prob': ai_prediction_prob,
                'sentiment': sentiment
            })

        # Train AI periodically on fresh data cache
        self.train_adaptive_ai(historical_data_cache)

        # Sort pairs by highest composite score
        scored_opportunities = sorted(scored_opportunities, key=lambda x: x['score'], reverse=True)
        return scored_opportunities

    def execute_trade(self, symbol, amount_usd, price):
        """Executes a market order on Kraken factoring in fees."""
        try:
            # Calculate amount of asset to buy
            asset_amount = amount_usd / price
            
            logging.info(f"PLACING BUY ORDER: Buying {asset_amount:.4f} of {symbol} at ~{price}")
            
            # Live execution code (Uncomment when ready for live funds):
            # order = self.exchange.create_market_buy_order(symbol, asset_amount)
            # logging.info(f"Order executed: {order}")
            
            # Simulated execution log for safety
            fee_cost = amount_usd * self.estimated_fee_rate
            logging.info(f"Trade simulated successfully. Estimated Fee: ${fee_cost:.4f}")
            
        except Exception as e:
            logging.error(f"Failed to execute trade for {symbol}: {e}")

    def run(self, capital_usd=50.0):
        """Main execution loop designed for small capital accumulation."""
        logging.info("Starting Kraken AI Trading Bot...")
        
        pairs = self.fetch_all_tradable_pairs()
        if not pairs:
            logging.critical("No pairs found. Exiting.")
            return

        while True:
            try:
                logging.info("Scanning all Kraken pairs for optimal setups...")
                ranked_pairs = self.scan_and_rank_pairs(pairs)
                
                if ranked_pairs:
                    best_trade = ranked_pairs[0]
                    logging.info(f"Best opportunity found: {best_trade['symbol']} with Score: {best_trade['score']:.4f}")

                    # Threshold to trigger a trade (e.g., Composite score > 0.65)
                    if best_trade['score'] > 0.65:
                        logging.info(f"Score exceeds threshold! Executing trade on {best_trade['symbol']}")
                        self.execute_trade(best_trade['symbol'], capital_usd, best_trade['price'])
                    else:
                        logging.info("Market conditions suboptimal. Holding capital.")
                
                # Wait 1 hour before next scan loop to respect rate limits and timeframe
                logging.info("Sleeping for 1 hour before next market scan...")
                time.sleep(3600)
                
            except Exception as e:
                logging.error(f"Error in main loop: {e}")
                time.sleep(60)

# --- Execution Block ---
if __name__ == "__main__":
    # Replace with your Kraken API credentials
    API_KEY = "YOUR_KRAKEN_API_KEY"
    API_SECRET = "YOUR_KRAKEN_SECRET_KEY"
    
    bot = KrakenAIBot(api_key=API_KEY, api_secret=API_SECRET, sandbox=True)
    bot.run(capital_usd=25.0) # Optimized for small capital testing

