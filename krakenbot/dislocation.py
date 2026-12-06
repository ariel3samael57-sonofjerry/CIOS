import time
from typing import Dict, List

from .market import get_ticker
from .paper_policy import calculate_min_net_profit


def detect_dislocation(tickers: Dict[str, Dict], features: Dict[str, List[float]]) -> None:
    threshold_z_score = 3.0
    threshold_residual = 0.01
    min_net_profit = calculate_min_net_profit()

    for pair, ticker_data in tickers.items():
        if pair != 'XXBTZUSD':
            continue

        btc_mid = ticker_data['mid']
        residual = features[pair]['residual']
        z_score = features[pair]['z_score']
        spread = ticker_data['spread']

        if abs(z_score) > threshold_z_score and abs(residual) > threshold_residual:
            implied_edge = spread + min_net_profit
            if residual > implied_edge:
                journal_event(pair, 'DISLOCATION', residual=residual, z_score=z_score, implied_edge=implied_edge)


def journal_event(pair: str, event_type: str, **kwargs) -> None:
    event = {
        'ts': time.time(),
        'pair': pair,
        'event_type': event_type,
        **kwargs
    }
    with open('data/journal.jsonl', 'a') as f:
        f.write(f"{json.dumps(event)}\n")


if __name__ == '__main__':
    tickers = get_ticker()
    features = {
        'XXBTZUSD': {'residual': 0.02, 'z_score': 3.5},
        'XETHZUSD': {'residual': 0.01, 'z_score': 2.0}
    }
    detect_dislocation(tickers, features)
