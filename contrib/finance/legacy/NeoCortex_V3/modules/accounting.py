import pandas as pd
from datetime import datetime

class SovereignAccountant:
    def __init__(self, filename="data/tax_ledger.csv"):
        self.filename = filename

    def record_transaction(self, symbol, side, qty, price, fee):
        data = {
            "timestamp": datetime.now(),
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "price": price,
            "fee": fee,
            "tax_basis": qty * price * 0.22 # Estimated capital gains
        }
        df = pd.DataFrame([data])
        df.to_csv(self.filename, mode='a', header=not os.path.exists(self.filename), index=False)
