import pandas as pd
from datetime import datetime

class AccountantV4:
    def log_and_report(self, trade_data):
        """Captures cost basis, fees, and profit for tax reporting"""
        trade_data['timestamp'] = datetime.now()
        trade_data['tax_estimate_usd'] = trade_data['profit_usd'] * 0.20
        
        df = pd.DataFrame([trade_data])
        df.to_csv("data/tax_ledger.csv", mode='a', header=False, index=False)
        print(">>> Tax Ledger Updated.")
