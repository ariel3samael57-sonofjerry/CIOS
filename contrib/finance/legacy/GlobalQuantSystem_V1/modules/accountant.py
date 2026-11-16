import pandas as pd
import os
from datetime import datetime

class TaxAccountant:
    def __init__(self):
        self.tax_log = "data/tax_report.csv"
        self.history_log = "data/trade_history.csv"
        self._init_files()

    def _init_files(self):
        if not os.path.exists(self.tax_log):
            df = pd.DataFrame(columns=['Timestamp', 'Asset', 'Exchange', 'Type', 'Size', 'Price', 'Fee', 'Capital_Gain_USD', 'Tax_Provision'])
            df.to_csv(self.tax_log, index=False)

    def log_trade(self, asset, buy_p, sell_p, size, fee, exchange):
        """Calculates profit and sets aside 20% for tax reporting."""
        profit = (sell_p - buy_p) * size - fee
        tax_provision = profit * 0.20 if profit > 0 else 0
        
        new_entry = {
            'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'Asset': asset,
            'Exchange': exchange,
            'Type': 'FIFO_CLOSE',
            'Size': size,
            'Price': sell_p,
            'Fee': fee,
            'Capital_Gain_USD': round(profit, 4),
            'Tax_Provision': round(tax_provision, 4)
        }
        
        df = pd.DataFrame([new_entry])
        df.to_csv(self.tax_log, mode='a', header=False, index=False)
        print(f"Tax Record Logged: {asset} | Profit: ${profit:.2f}")
