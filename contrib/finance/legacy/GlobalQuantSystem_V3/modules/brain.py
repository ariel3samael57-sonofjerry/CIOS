import numpy as np
import pandas_ta as ta
from scikit_learn.ensemble import GradientBoostingClassifier

class AIBrain:
    def get_hurst_exponent(self, prices):
        """Measures if market is trending (H>0.5) or mean-reverting (H<0.5)"""
        lags = range(2, 20)
        tau = [np.sqrt(np.std(np.subtract(prices[lag:], prices[:-lag]))) for lag in lags]
        return np.polyfit(np.log(lags), np.log(tau), 1)[0] * 2.0

    def fourier_cycle_analysis(self, df):
        """Detects dominant price cycles through noise"""
        close_prices = df['close'].values
        fft = np.fft.fft(close_prices)
        frequencies = np.fft.fftfreq(len(close_prices))
        return frequencies[np.argmax(np.abs(fft))]

    def ml_predict(self, df):
        """Predicts high-probability movements using ML"""
        df['RSI'] = ta.rsi(df['close'], length=14)
        df['EMA'] = ta.ema(df['close'], length=20)
        X = df[['RSI', 'EMA']].tail(100).fillna(0)
        y = (df['close'].shift(-1) > df['close']).astype(int).tail(100)
        
        model = GradientBoostingClassifier(n_estimators=100)
        model.fit(X[:-1], y[:-1])
        return model.predict_proba(X.tail(1))[0][1] # Win probability (0.0 to 1.0)
