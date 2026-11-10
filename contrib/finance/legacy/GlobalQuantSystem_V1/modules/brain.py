import numpy as np
import pandas_ta as ta
from sklearn.ensemble import GradientBoostingClassifier

class AI_Brain:
    def calculate_hurst(self, series):
        """Hurst Exponent: > 0.5 = Trending (Predictable), < 0.5 = Mean Reverting"""
        lags = range(2, 20)
        tau = [np.sqrt(np.std(np.subtract(series[lag:], series[:-lag]))) for lag in lags]
        return np.polyfit(np.log(lags), np.log(tau), 1)[0] * 2.0

    def get_prediction(self, df):
        if len(df) < 50: return 0, 0
        
        # Math Layer: Patterns
        df['RSI'] = ta.rsi(df['close'], length=14)
        hurst = self.calculate_hurst(df['close'].values)
        
        # If market is random (Hurst < 0.55), confidence is 0
        if hurst < 0.55: return 0, 0
        
        # AI Layer: Gradient Boosting
        X = df[['RSI', 'close']].tail(30).values
        y = (df['close'].shift(-1) > df['close']).astype(int).tail(30).values
        
        model = GradientBoostingClassifier()
        model.fit(X[:-1], y[:-1])
        
        prob = model.predict_proba(X[-1:])[0]
        confidence = np.max(prob)
        signal = model.predict(X[-1:])[0] # 1 for Buy, 0 for Sell
        
        return signal, confidence
