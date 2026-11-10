import csv
import os

class TaxAccountant:
    def __init__(self, filename="data/tax_ledger.csv"):
        self.filename = filename
        if not os.path.exists(self.filename):
            with open(self.filename, 'w') as f:
                f.write("timestamp,asset,buy_price,sell_price,profit_usd,tax_owing\n")

    def report_trade(self, asset, buy, sell, qty):
        profit = (sell - buy) * qty
        tax = profit * 0.20 # Estimated Capital Gains
        with open(self.filename, 'a') as f:
            f.write(f"{datetime.datetime.now()},{asset},{buy},{sell},{profit},{tax}\n")
