import pandas as pd
import os
from datetime import datetime

class TaxAccountantV2:
    def __init__(self):
        self.log_path = "data/tax_history.csv"
        if not os.path.exists("data"): os.makedirs("data")
        if not os.path.exists(self.log_path):
            pd.DataFrame(columns=['Date', 'Asset', 'Entry', 'Exit', 'Pnl', 'Tax_Setaside']).to_csv(self.log_path, index=False)

    def record_transaction(self, asset, entry, exit, size):
        pnl = (exit - entry) * size
        tax = pnl * 0.20 if pnl > 0 else 0
        
        data = {
            'Date': datetime.now(),
            'Asset': asset,
            'Entry': entry,
            'Exit': exit,
            'Pnl': pnl,
            'Tax_Setaside': tax
        }
        pd.DataFrame([data]).to_csv(self.log_path, mode='a', header=False, index=False)
