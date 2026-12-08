import sqlite3
def create_ledger(db_path):
    conn = sqlite3.connect(db_path)
    conn.execute('''CREATE TABLE IF NOT EXISTS positions
        (id INTEGER PRIMARY KEY, sleeve TEXT, pool TEXT, range TEXT,
         fees REAL, il REAL, gas REAL, pnl REAL)''')
    conn.commit()
    return conn
def simulate_position(sleeve, snapshot, policy):
    # paper only: IL, fees, gas vs hold; no keys, no tx
    return {"fees":0.0, "il":0.0, "gas":0.0, "pnl_vs_hold":0.0}
