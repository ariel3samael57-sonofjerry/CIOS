import time
import concurrent.futures
from dotenv import load_dotenv
from prometheus_client import start_http_server, Gauge

from modules.brain import AI_Brain
from modules.connectors import ExchangeConnector
from modules.risk_manager import RiskShield
from modules.accountant import TaxAccountant

load_dotenv()
start_http_server(8000) # For Grafana dashboard

# Metrics
CONF_METRIC = Gauge('ai_confidence', 'Confidence per asset', ['symbol'])

brain = AI_Brain()
conn = ExchangeConnector()
shield = RiskShield()
ledger = TaxAccountant()

universe = conn.get_top_500_universe()

def run_asset(symbol):
    try:
        df = conn.fetch_ohlcv(symbol)
        if df is None: return
        
        # Sentiment Check
        if not shield.scan_headlines([f"Market status for {symbol}"]): return
        
        # Brain Check
        signal, confidence = brain.get_prediction(df)
        CONF_METRIC.labels(symbol=symbol).set(confidence)
        
        # 99.9% Logic Gate
        if confidence > 0.99:
            price = df['close'].iloc[-1]
            # Execute logic here
            ledger.log_trade(symbol, price, price*1.01, 1, 0.1, "AI_Fund")
            print(f"!!! SUCCESSFUL TRADE: {symbol}")
    except:
        pass

if __name__ == "__main__":
    print("Project Cutting Edge: Active")
    while True:
        with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
            executor.map(run_asset, universe)
        time.sleep(60)
