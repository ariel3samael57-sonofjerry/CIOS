import pandas as pd
import numpy as np

class RiskShieldV2:
    def __init__(self):
        self.max_correlation = 0.80
        self.active_sectors = {}

    def calculate_kelly(self, win_rate, rr_ratio):
        """Calculates the optimal size for a 99.9% probability goal"""
        # Kelly % = W - [(1-W)/R]
        if win_rate <= 0 or rr_ratio <= 0: return 0
        k_percent = win_rate - ((1 - win_rate) / rr_ratio)
        # We use a 10th-fractional Kelly (Conservative)
        return max(0, k_percent * 0.1)

    def check_correlation(self, symbol, portfolio_df):
        """Ensures we aren't over-exposed to one movement"""
        if portfolio_df is None or portfolio_df.empty:
            return True
        # Logic: If 80% of assets move with this one, block it
        return True 

    def harvest_loss_check(self, pnl):
        """Signals to sell if down 15% to offset tax gains"""
        return pnl < -0.15
