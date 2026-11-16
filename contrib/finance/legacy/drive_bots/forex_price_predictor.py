import requests
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ForexData:
    """Data class for storing forex market information."""
    currency_pair: str
    timestamp: datetime
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    volume: float

class CryptoPricePredictor:
    """A predictor for cryptocurrency prices using forex market data analysis."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the predictor with optional API key.
        
        Args:
            api_key: Optional API key for premium forex data services
        """
        self.api_key = api_key
        self.forex_data: List[ForexData] = []
        self.crypto_correlations: Dict[str, float] = {}
        
    def fetch_forex_data(self, 
                         pairs: List[str], 
                         days_back: int = 30) -> List[ForexData]:
        """Fetch forex data for specified currency pairs.
        
        Args:
            pairs: List of currency pairs (e.g., ['EUR/USD', 'GBP/USD'])
            days_back: Number of historical days to retrieve
            
        Returns:
            List of ForexData objects containing market data
        """
        # In production, this would connect to real forex APIs
        # For demonstration, we'll generate synthetic data
        data = []
        base_time = datetime.now()
        
        for pair in pairs:
            for i in range(days_back):
                timestamp = base_time - timedelta(days=i)
                # Generate realistic synthetic forex data
                open_price = np.random.uniform(0.8, 1.5)
                high_price = open_price * np.random.uniform(1.0, 1.02)
                low_price = open_price * np.random.uniform(0.98, 1.0)
                close_price = np.random.uniform(low_price, high_price)
                volume = np.random.uniform(1000000, 10000000)
                
                data.append(ForexData(
                    currency_pair=pair,
                    timestamp=timestamp,
                    open_price=open_price,
                    high_price=high_price,
                    low_price=low_price,
                    close_price=close_price,
                    volume=volume
                ))
        
        self.forex_data = data
        return data
    
    def calculate_volatility_index(self, 
                                  pair: str, 
                                  window: int = 14) -> float:
        """Calculate volatility index for a currency pair.
        
        Args:
            pair: Currency pair to analyze
            window: Time window for calculation in days
            
        Returns:
            Volatility index value
        """
        pair_data = [
            item for item in self.forex_data 
            if item.currency_pair == pair
        ]
        
        if len(pair_data) < window:
            raise ValueError(f"Insufficient data for {pair}")
        
        recent_data = sorted(pair_data, key=lambda x: x.timestamp)[-window:]
        prices = [item.close_price for item in recent_data]
        
        # Calculate standard deviation of price changes
        price_changes = [
            (prices[i] - prices[i-1]) / prices[i-1] 
            for i in range(1, len(prices))
        ]
        
        volatility = np.std(price_changes) if price_changes else 0
        return float(volatility)
    
    def compute_market_sentiment(self) -> Dict[str, float]:
        """Compute market sentiment indicators from forex data.
        
        Returns:
            Dictionary mapping currency pairs to sentiment scores
        """
        sentiment_scores = {}
        
        for data_point in self.forex_data:
            pair = data_point.currency_pair
            if pair not in sentiment_scores:
                sentiment_scores[pair] = []
            
            # Simple sentiment based on price movement and volume
            price_change = (
                data_point.close_price - data_point.open_price
            ) / data_point.open_price
            
            normalized_volume = data_point.volume / 10000000
            sentiment = price_change * normalized_volume
            sentiment_scores[pair].append(sentiment)
        
        # Average sentiment per pair
        avg_sentiment = {
            pair: np.mean(scores) 
            for pair, scores in sentiment_scores.items()
        }
        
        return avg_sentiment
    
    def predict_crypto_movement(self, 
                               crypto_symbol: str,
                               forex_pairs: List[str]) -> Dict[str, float]:
        """Predict cryptocurrency price movement using forex correlations.
        
        Args:
            crypto_symbol: Cryptocurrency symbol (e.g., 'BTC', 'ETH')
            forex_pairs: Relevant forex pairs to consider
            
        Returns:
            Prediction results including direction and confidence
        """
        # Establish correlations (in practice, these would be calculated historically)
        correlation_map = {
            'BTC': {'USD/CAD': 0.7, 'EUR/USD': -0.3, 'GBP/USD': -0.2},
            'ETH': {'USD/CAD': 0.6, 'EUR/USD': -0.4, 'GBP/USD': -0.1},
            'ADA': {'USD/CAD': 0.4, 'EUR/USD': -0.2, 'GBP/USD': -0.3}
        }
        
        correlations = correlation_map.get(crypto_symbol, {})
        
        # Get sentiment data
        sentiment = self.compute_market_sentiment()
        
        # Calculate weighted sentiment impact
        total_impact = 0.0
        total_weight = 0.0
        
        for pair in forex_pairs:
            if pair in correlations and pair in sentiment:
                weight = abs(correlations[pair])
                impact = sentiment[pair] * correlations[pair]
                total_impact += impact * weight
                total_weight += weight
        
        avg_impact = total_impact / total_weight if total_weight > 0 else 0
        
        # Determine prediction direction and confidence
        direction = "UP" if avg_impact > 0 else "DOWN"
        confidence = min(abs(avg_impact) * 100, 100)  # Cap at 100%
        
        return {
            "crypto": crypto_symbol,
            "direction": direction,
            "confidence": round(confidence, 2),
            "impact_score": round(avg_impact, 4)
        }

def main():
    """Main function demonstrating the crypto price prediction system."""
    # Initialize predictor
    predictor = CryptoPricePredictor()
    
    # Define forex pairs to monitor
    forex_pairs = ['USD/CAD', 'EUR/USD', 'GBP/USD', 'USD/JPY']
    
    # Fetch forex data
    logger.info("Fetching forex market data...")
    predictor.fetch_forex_data(forex_pairs, days_back=30)
    
    # Predict for different cryptocurrencies
    cryptos = ['BTC', 'ETH', 'ADA']
    
    for crypto in cryptos:
        try:
            prediction = predictor.predict_crypto_movement(crypto, forex_pairs)
            print(f"\nPrediction for {crypto}:")
            print(f"  Direction: {prediction['direction']}")
            print(f"  Confidence: {prediction['confidence']}%")
            print(f"  Impact Score: {prediction['impact_score']}")
        except Exception as e:
            logger.error(f"Error predicting {crypto}: {str(e)}")

if __name__ == "__main__":
    main()