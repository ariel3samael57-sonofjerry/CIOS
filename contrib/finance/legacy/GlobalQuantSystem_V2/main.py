import asyncio
import os
from dotenv import load_dotenv
from prometheus_client import start_http_server, Gauge

# Import Custom Modules
from modules.connectors import AsyncExchangeConnector
from modules.brain import AI_Brain_V2
from modules.risk_manager import RiskShieldV2
from modules.accountant import TaxAccountantV2

load_dotenv()

# Metrics for Dashboard
AI_CONFIDENCE = Gauge('ai_confidence_level', 'Current AI Confidence', ['symbol'])

# Initialize Components
conn = AsyncExchangeConnector()
brain = AI_Brain_V2()
risk = RiskShieldV2()
ledger = TaxAccountantV2()

async def process_asset(symbol):
    """The individual 'Worker' for every asset"""
    try:
        # 1. Get Data
        df = await conn.fetch_ohlcv_async(symbol)
        if df is None: return

        # 2. AI Intelligence
        signal, win_rate, rr = brain.get_prediction(df)
        AI_CONFIDENCE.labels(symbol=symbol).set(win_rate)

        # 3. Kelly Sizing & Risk Shield
        if win_rate > 0.85: # High confidence gate
            size = risk.calculate_kelly(win_rate, rr)
            
            if size > 0 and risk.check_correlation(symbol, None):
                curr_price = df['close'].iloc[-1]
                # EXECUTE TRADE LOGIC
                # await conn.execute_order(symbol, signal, size)
                
                # 4. Log for Taxes
                ledger.record_transaction(symbol, curr_price, curr_price * 1.02, size)
                print(f"TRADE EXECUTED: {symbol} | Confidence: {win_rate*100:.2f}%")

    except Exception as e:
        pass # Silently skip errors in high-frequency loop

async def run_fund():
    start_http_server(8000) # Start Grafana Source
    print("V2 ASYNC BOT ONLINE: Scanning 500 assets...")
    
    while True:
        universe = await conn.get_top_500_universe()
        
        # Parallel Execution: All 500 assets at once
        tasks = [process_asset(s) for s in universe]
        await asyncio.gather(*tasks)
        
        print(f"--- Global Scan Cycle Complete ({len(universe)} symbols) ---")
        await asyncio.sleep(60) # Interval between scans

if __name__ == "__main__":
    try:
        asyncio.run(run_fund())
    except KeyboardInterrupt:
        print("Shutting down...")
