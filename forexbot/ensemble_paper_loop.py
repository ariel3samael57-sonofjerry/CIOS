"""
CIOS Forex Ensemble Paper Loop
Paper-only integration, grading scoreboard, and shadow veto logic.
"""

import json
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

@dataclass
class PaperTrade:
    sleeve: str
    direction: str
    entry_price: float
    exit_price: float
    pnl: float
    timestamp: float
    executed: bool = False

@dataclass
class SleeveStats:
    trades: List[PaperTrade] = field(default_factory=list)
    wins: int = 0
    losses: int = 0
    total_pnl: float = 0.0
    
    def add_trade(self, trade: PaperTrade):
        self.trades.append(trade)
        self.total_pnl += trade.pnl
        if trade.pnl > 0:
            self.wins += 1
        else:
            self.losses += 1

class EnsemblePaperLoop:
    def __init__(self, sleeves: List[str]):
        self.sleeves = sleeves
        self.stats: Dict[str, SleeveStats] = {s: SleeveStats() for s in sleeves}
        self.vetoed: List[str] = []
        self.start_time = time.time()

    def process_signal(self, sleeve: str, signal: Dict) -> Optional[PaperTrade]:
        """
        Process a signal from a sleeve.
        Returns a PaperTrade if the signal passes shadow veto, else None.
        """
        if sleeve not in self.sleeves:
            return None

        # Shadow Veto Logic
        # Example: Veto if confidence is too low or regime mismatch
        confidence = signal.get('confidence', 0.0)
        regime = signal.get('regime', 'unknown')
        
        if confidence < 0.5 or regime == 'high_volatility':
            self.vetoed.append(sleeve)
            return None

        # Simulate Execution (Paper Only)
        entry_price = signal.get('price', 0.0)
        # Simulate exit with deterministic slippage/spread
        slippage = 0.0001
        if signal.get('direction') == 'buy':
            exit_price = entry_price + slippage
        else:
            exit_price = entry_price - slippage

        # Calculate PNL (simplified for paper loop)
        pnl = (exit_price - entry_price) if signal.get('direction') == 'buy' else (entry_price - exit_price)
        
        trade = PaperTrade(
            sleeve=sleeve,
            direction=signal.get('direction', 'buy'),
            entry_price=entry_price,
            exit_price=exit_price,
            pnl=pnl,
            timestamp=time.time()
        )
        
        self.stats[sleeve].add_trade(trade)
        return trade

    def get_scoreboard(self) -> Dict[str, Dict]:
        """
        Generate grading scoreboard per sleeve.
        """
        scoreboard = {}
        for sleeve, stats in self.stats.items():
            total_trades = len(stats.trades)
            win_rate = (stats.wins / total_trades) if total_trades > 0 else 0.0
            expectancy = (stats.total_pnl / total_trades) if total_trades > 0 else 0.0
            
            scoreboard[sleeve] = {
                'trades': total_trades,
                'wins': stats.wins,
                'losses': stats.losses,
                'win_rate': win_rate,
                'total_pnl': stats.total_pnl,
                'expectancy': expectancy,
                'vetoed_count': len([v for v in self.vetoed if v == sleeve])
            }
        return scoreboard

    def check_stop_rule(self) -> bool:
        """
        Check if stop rule is triggered (50 graded trades or Jan 15 2027).
        """
        total_trades = sum(len(s.trades) for s in self.stats.values())
        if total_trades >= 50:
            return True
        
        # Jan 15 2027 timestamp
        stop_date = 1799942400.0 
        if time.time() >= stop_date:
            return True
            
        return False

def run_paper_loop(sleeves: List[str], signals: List[Dict]) -> Dict:
    """
    Main entry point for the paper loop.
    """
    loop = EnsemblePaperLoop(sleeves)
    
    for signal in signals:
        sleeve = signal.get('sleeve')
        if sleeve:
            loop.process_signal(sleeve, signal)
            
    scoreboard = loop.get_scoreboard()
    stop_triggered = loop.check_stop_rule()
    
    return {
        'scoreboard': scoreboard,
        'stop_rule_triggered': stop_triggered,
        'vetoed_signals': loop.vetoed
    }

if __name__ == "__main__":
    # Example usage
    sleeves = ['sleeve_a', 'sleeve_b']
    signals = [
        {'sleeve': 'sleeve_a', 'direction': 'buy', 'price': 1.10, 'confidence': 0.8, 'regime': 'trending'},
        {'sleeve': 'sleeve_b', 'direction': 'sell', 'price': 1.20, 'confidence': 0.4, 'regime': 'high_volatility'}
    ]
    
    result = run_paper_loop(sleeves, signals)
    print(json.dumps(result, indent=2))
