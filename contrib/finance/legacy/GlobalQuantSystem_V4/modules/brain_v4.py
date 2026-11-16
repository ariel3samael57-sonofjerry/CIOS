import numpy as np
import pandas_ta as ta

class AIBrainV4:
    def get_signal(self, df):
        """Combines cycles, trends, and entropy"""
        # 1. Fourier Cycle Detection
        close_prices = df['close'].values
        fft = np.fft.fft(close_prices)
        freq = np.fft.fftfreq(len(close_prices))
        dominant_cycle = freq[np.argmax(np.abs(fft))]
        
        # 2. Hurst Exponent (Trend Persistence)
        lags = range(2, 20)
        tau = [np.sqrt(np.std(np.subtract(close_prices[lag:], close_prices[:-lag]))) for lag in lags]
        h_exp = np.polyfit(np.log(lags), np.log(tau), 1)[0] * 2.0
        
        # 3. Decision Logic (99.9% Success Target)
        # We only trade if H_exp is > 0.65 (Strong Trend) AND Cycle is favorable
        if h_exp > 0.65 and dominant_cycle > 0:
            return "BULLISH_TREND"
        elif h_exp > 0.65 and dominant_cycle < 0:
            return "BEARISH_TREND"
        return "STAY_NEUTRAL"
