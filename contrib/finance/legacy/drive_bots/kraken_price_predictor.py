import hashlib
import hmac
import base64
import time
import json
import urllib.parse
from typing import Dict, List, Optional, Tuple, Any
import requests

class KrakenAPI:
    """Kraken API client for retrieving market data and account information."""
    
    def __init__(self, api_key: str, api_secret: str):
        """
        Initialize the Kraken API client.
        
        Args:
            api_key: The Kraken API key
            api_secret: The Kraken API secret
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.api_url = "https://api.kraken.com"
    
    def _get_kraken_signature(self, urlpath: str, data: Dict[str, Any]) -> str:
        """
        Generate the Kraken API signature.
        
        Args:
            urlpath: The API endpoint path
            data: The request data
            
        Returns:
            The base64 encoded signature
        """
        postdata = urllib.parse.urlencode(data)
        encoded = (str(data['nonce']) + postdata).encode()
        message = urlpath.encode() + hashlib.sha256(encoded).digest()
        
        mac = hmac.new(base64.b64decode(self.api_secret), message, hashlib.sha512)
        sigdigest = base64.b64encode(mac.digest())
        return sigdigest.decode()
    
    def _kraken_request(self, uri_path: str, data: Dict[str, Any]) -> Dict:
        """
        Make a request to the Kraken API.
        
        Args:
            uri_path: The API endpoint path
            data: The request data
            
        Returns:
            The JSON response from the API
        """
        headers = {
            'API-Key': self.api_key,
            'API-Sign': self._get_kraken_signature(uri_path, data)
        }
        response = requests.post(
            self.api_url + uri_path,
            headers=headers,
            data=data
        )
        return response.json()
    
    def get_account_balance(self) -> Dict:
        """
        Get account balance.
        
        Returns:
            Dictionary containing account balances
        """
        data = {
            'nonce': int(1000 * time.time())
        }
        return self._kraken_request('/0/private/Balance', data)
    
    def get_ticker_information(self, pair: str) -> Dict:
        """
        Get ticker information for a trading pair.
        
        Args:
            pair: Trading pair (e.g., XXBTZUSD)
            
        Returns:
            Dictionary containing ticker information
        """
        response = requests.get(f"{self.api_url}/0/public/Ticker?pair={pair}")
        return response.json()
    
    def get_ohlc_data(self, pair: str, interval: int = 1) -> Dict:
        """
        Get OHLC data for a trading pair.
        
        Args:
            pair: Trading pair (e.g., XXBTZUSD)
            interval: Time frame interval in minutes (default: 1)
            
        Returns:
            Dictionary containing OHLC data
        """
        response = requests.get(
            f"{self.api_url}/0/public/OHLC?pair={pair}&interval={interval}"
        )
        return response.json()

class CryptoPredictor:
    """Crypto price movement predictor using advanced financial mathematics."""
    
    def __init__(self, kraken_api: KrakenAPI):
        """
        Initialize the crypto predictor.
        
        Args:
            kraken_api: Initialized KrakenAPI instance
        """
        self.kraken_api = kraken_api
    
    def calculate_fractal_dimension(self, prices: List[float]) -> float:
        """
        Calculate the fractal dimension of price movements.
        
        Args:
            prices: List of price values
            
        Returns:
            Fractal dimension value
        """
        if len(prices) < 3:
            return 1.0
        
        # Calculate variations in price
        variations = [abs(prices[i] - prices[i-1]) for i in range(1, len(prices))]
        
        # Calculate fractal dimension using Hurst exponent approach
        total_range = max(prices) - min(prices)
        if total_range == 0:
            return 1.0
            
        avg_variation = sum(variations) / len(variations)
        fractal_dimension = 1 + (avg_variation / total_range)
        
        return min(fractal_dimension, 2.0)
    
    def calculate_volatility_ratio(self, prices: List[float], window: int = 14) -> float:
        """
        Calculate volatility ratio based on recent price movements.
        
        Args:
            prices: List of price values
            window: Number of periods to consider
            
        Returns:
            Volatility ratio
        """
        if len(prices) < window:
            return 0.0
            
        # Calculate standard deviation over the window
        recent_prices = prices[-window:]
        mean_price = sum(recent_prices) / len(recent_prices)
        variance = sum((p - mean_price) ** 2 for p in recent_prices) / len(recent_prices)
        std_dev = variance ** 0.5
        
        # Normalize by current price
        current_price = prices[-1]
        if current_price == 0:
            return 0.0
            
        return std_dev / current_price
    
    def predict_price_movement(self, pair: str, timeframe: str = "1") -> Dict[str, Any]:
        """
        Predict price movement using advanced financial mathematics.
        
        Args:
            pair: Trading pair (e.g., XXBTZUSD)
            timeframe: Timeframe for analysis (default: "1" minute)
            
        Returns:
            Dictionary containing prediction results
        """
        # Get OHLC data
        ohlc_data = self.kraken_api.get_ohlc_data(pair, int(timeframe))
        
        if not ohlc_data or "result" not in ohlc_data:
            return {"error": "Failed to retrieve OHLC data"}
        
        # Extract price data
        pair_key = list(ohlc_data["result"].keys())[0] if pair == "XXBTZUSD" else pair
        ohlc_list = ohlc_data["result"][pair_key]
        
        # Extract closing prices
        close_prices = [float(candle[4]) for candle in ohlc_list]
        
        if len(close_prices) < 10:
            return {"error": "Insufficient data for analysis"}
        
        # Calculate predictive indicators
        fractal_dim = self.calculate_fractal_dimension(close_prices)
        vol_ratio = self.calculate_volatility_ratio(close_prices)
        
        # Advanced financial math model for prediction
        # This combines momentum, mean reversion, and fractal properties
        momentum_factor = (close_prices[-1] - close_prices[-5]) / close_prices[-5] if len(close_prices) >= 5 else 0
        mean_reversion_signal = (sum(close_prices[-10:]) / 10 - close_prices[-1]) / close_prices[-1] if len(close_prices) >= 10 else 0
        
        # Combined prediction score (-1 to 1)
        # Positive indicates upward movement prediction
        prediction_score = (
            momentum_factor * 0.4 +
            mean_reversion_signal * 0.3 +
            (2 - fractal_dim) * 0.2 +  # Lower fractal dimension indicates more predictable patterns
            (0.01 - vol_ratio) * 0.1   # Lower volatility ratio suggests stability
        )
        
        # Determine confidence level based on consistency of signals
        signal_consistency = abs(momentum_factor) + abs(mean_reversion_signal)
        confidence = min(signal_consistency * 100, 100)
        
        # Prediction direction
        direction = "UP" if prediction_score > 0 else "DOWN" if prediction_score < 0 else "NEUTRAL"
        
        return {
            "prediction": {
                "direction": direction,
                "confidence": round(confidence, 2),
                "score": round(prediction_score, 4),
                "timestamp": time.time()
            },
            "indicators": {
                "fractal_dimension": round(fractal_dim, 4),
                "volatility_ratio": round(vol_ratio, 4),
                "momentum_factor": round(momentum_factor, 4),
                "mean_reversion_signal": round(mean_reversion_signal, 4)
            },
            "current_price": close_prices[-1],
            "analysis_periods": len(close_prices)
        }

def main():
    """Main function to run the crypto price prediction system."""
    print("=== Crypto Price Movement Predictor ===")
    print("This system uses advanced financial mathematics to predict crypto price movements.")
    print()
    
    # Prompt for API credentials
    api_key = input("Enter your Kraken API Key: ").strip()
    api_secret = input("Enter your Kraken API Secret: ").strip()
    
    if not api_key or not api_secret:
        print("Error: API credentials are required.")
        return
    
    try:
        # Initialize Kraken API client
        kraken_api = KrakenAPI(api_key, api_secret)
        
        # Test API connection
        print("\nTesting API connection...")
        balance_response = kraken_api.get_account_balance()
        
        if balance_response.get("error"):
            print(f"API Error: {balance_response['error']}")
            return
        
        print("API connection successful!")
        
        # Initialize predictor
        predictor = CryptoPredictor(kraken_api)
        
        # Main prediction loop
        while True:
            print("\n--- Price Prediction ---")
            pair = input("Enter trading pair (e.g., XXBTZUSD for BTC/USD) or 'quit' to exit: ").strip()
            
            if pair.lower() == 'quit':
                break
                
            if not pair:
                pair = "XXBTZUSD"  # Default to Bitcoin/USD
            
            timeframe = input("Enter timeframe in minutes (1, 5, 15, 60, etc.) [default: 1]: ").strip()
            if not timeframe:
                timeframe = "1"
                
            try:
                timeframe_int = int(timeframe)
                if timeframe_int <= 0:
                    raise ValueError("Timeframe must be positive")
            except ValueError as e:
                print(f"Invalid timeframe: {e}")
                continue
            
            print(f"\nAnalyzing {pair} with {timeframe}-minute intervals...")
            
            # Get prediction
            prediction_result = predictor.predict_price_movement(pair, timeframe)
            
            if "error" in prediction_result:
                print(f"Prediction error: {prediction_result['error']}")
                continue
            
            # Display results
            pred = prediction_result["prediction"]
            indicators = prediction_result["indicators"]
            
            print(f"\n--- Prediction Results ---")
            print(f"Current Price: ${prediction_result['current_price']:,.2f}")
            print(f"Direction: {pred['direction']}")
            print(f"Confidence: {pred['confidence']}%")
            print(f"Score: {pred['score']}")
            print(f"\nIndicators:")
            print(f"  Fractal Dimension: {indicators['fractal_dimension']}")
            print(f"  Volatility Ratio: {indicators['volatility_ratio']}")
            print(f"  Momentum Factor: {indicators['momentum_factor']}")
            print(f"  Mean Reversion Signal: {indicators['mean_reversion_signal']}")
            print(f"  Analysis Periods: {prediction_result['analysis_periods']}")
            
            # Risk warning
            print(f"\n⚠️  DISCLAIMER: This is not financial advice. Predictions are based on mathematical models and may not reflect actual market conditions.")
            
    except KeyboardInterrupt:
        print("\n\nExiting...")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        print("Please check your API credentials and internet connection.")

if __name__ == "__main__":
    main()