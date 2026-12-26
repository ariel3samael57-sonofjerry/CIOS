import os
from dataclasses import dataclass
from dotenv import load_dotenv

@dataclass
class Config:
    key:str; secret:str; base_url:str
    nonce_path:str; poll:int; min_conf:float; max_pos:float
    risk:float; daily_loss:float; max_positions:int
    sl:float; tp:float; trail:float; max_spread:float; live:bool
    execute_orders:bool=False
    taker_fee:float=0.0026
    cooldown:int=300

def load(path='.env'):
    load_dotenv(path)
    return Config(
      os.getenv('KRAKEN_API_KEY',''),os.getenv('KRAKEN_API_SECRET',''),
      os.getenv('KRAKEN_BASE_URL','https://api.kraken.com'),
      os.getenv('KRAKEN_NONCE_PATH','data/kraken_nonce'),
      int(os.getenv('POLL_SECONDS','30')),float(os.getenv('MIN_CONFIDENCE','.62')),
      float(os.getenv('MAX_POSITION_FRACTION','.20')),float(os.getenv('RISK_PER_TRADE','.01')),
      float(os.getenv('MAX_DAILY_LOSS','.03')),int(os.getenv('MAX_OPEN_POSITIONS','3')),
      float(os.getenv('STOP_LOSS_PCT','.012')),float(os.getenv('TAKE_PROFIT_PCT','.024')),
      float(os.getenv('TRAILING_STOP_PCT','.010')),float(os.getenv('MAX_SPREAD_PCT','.003')),
      os.getenv('LIVE_TRADING','false').lower()=='true',
      os.getenv('EXECUTE_ORDERS','false').lower()=='true',
      float(os.getenv('TAKER_FEE','0.0026')),
      int(os.getenv('COOLDOWN_SECONDS','300')),
    )
