import numpy as np
import pandas_ta as ta
from sklearn.ensemble import RandomForestClassifier

class AI_Brain_V2:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100)

    def calculate_hurst(self, series):
        """Determines if path is predictable (>0.5) or random noise"""
        lags = range(2, 20)
        tau = [np.sqrt(np.std(np.subtract(series[lag:], series[:-lag]))) for lag in lags]
        return np.polyfit(np.log(lags), np.log(tau), 1)[0] * 2.0

    def get_prediction(self, df):
        if df is None or len(df) < 50:
            return 0, 0, 1.0
        
        # Logic Layer
        df['RSI'] = ta.rsi(df['close'], length=14)
        df['ATR'] = ta.atr(df['high'], df['low'], df['close'], length=14)
        hurst = self.calculate_hurst(df['close'].values)
        
        # If market is random noise, we return 0 confidence
        if hurst < 0.52:
            return 0, 0, 1.0

        # AI Prediction
        X = df[['RSI', 'close']].tail(30).values
        y = (df['close'].shift(-1) > df['close']).astype(int).tail(30).values
        
        # Simple training on the fly for demo; in production use pre-trained weights
        self.model.fit(X[:-1], y[:-1])
        prob = self.model.predict_proba(X[-1:])[0]
        confidence = np.max(prob)
        signal = self.model.predict(X[-1:])[0]
        
        # WinRate and Risk:Reward for Kelly Criterion
        est_win_rate = confidence
        est_rr = 2.0 # Assume 2:1 Reward to Risk ratio
        
        return signal, est_win_rate, est_rr
