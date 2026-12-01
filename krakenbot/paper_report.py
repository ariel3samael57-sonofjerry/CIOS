import json
import os
from datetime import datetime


def load_paper_state(path="data/paper_state.json"):
    """Load paper trading state from JSON file."""
    if not os.path.exists(path):
        return {}
    with open(path, 'r') as f:
        return json.load(f)


def load_params(path="data/paper_params.json"):
    """Load current paper trading parameters."""
    if not os.path.exists(path):
        return {}
    with open(path, 'r') as f:
        return json.load(f)


def calculate_metrics(state):
    """Calculate key metrics from paper state."""
    positions = state.get('positions', {})
    trades = state.get('trades', [])
    
    # Equity and PnL
    equity = state.get('equity', 0.0)
    realized_pnl = state.get('realized_pnl', 0.0)
    
    # Unrealized PnL and capital tied in losing positions
    unrealized_pnl = 0.0
    capital_tied_losing = 0.0
    hours_held_losing = 0.0
    
    for pos in positions.values():
        upnl = pos.get('unrealized_pnl', 0.0)
        unrealized_pnl += upnl
        
        if upnl < 0:
            capital_tied_losing += pos.get('cost_basis', 0.0)
            opened = pos.get('opened_at')
            if opened:
                try:
                    opened_dt = datetime.fromisoformat(opened.replace('Z', '+00:00'))
                    hours_held_losing += (datetime.now() - opened_dt).total_seconds() / 3600.0
                except:
                    pass
    
    # Win rate
    total_trades = len(trades)
    winning_trades = sum(1 for t in trades if t.get('pnl', 0) > 0)
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0.0
    
    # False positive rate
    signals = state.get('signals', {})
    total_signals = signals.get('SIGNAL', 0)
    filter_rejected = signals.get('FILTER_REJECTED', 0)
    false_positive_rate = (filter_rejected / total_signals * 100) if total_signals > 0 else 0.0
    
    return {
        'equity': equity,
        'realized_pnl': realized_pnl,
        'unrealized_pnl': unrealized_pnl,
        'capital_tied_losing': capital_tied_losing,
        'hours_held_losing': hours_held_losing,
        'win_rate': win_rate,
        'false_positive_rate': false_positive_rate,
        'total_trades': total_trades,
        'winning_trades': winning_trades
    }


def build_dashboard(state, params):
    """Build markdown dashboard from paper state and params."""
    metrics = calculate_metrics(state)
    params_id = params.get('id', 'unknown')
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    lines = [
        "# KrakenBot Paper Trading Daily Summary",
        f"**Generated:** {timestamp}",
        f"**Params ID:** `{params_id}`",
        "",
        "## Financial Metrics",
        f"- **Equity:** ${metrics['equity']:,.2f}",
        f"- **Realized PnL:** ${metrics['realized_pnl']:,.2f}",
        f"- **Unrealized PnL:** ${metrics['unrealized_pnl']:,.2f}",
        "",
        "## Risk Metrics",
        f"- **Capital Tied in Losing Positions:** ${metrics['capital_tied_losing']:,.2f}",
        f"- **Hours Held in Losing Positions:** {metrics['hours_held_losing']:.1f}h",
        "",
        "## Performance",
        f"- **Win Rate:** {metrics['win_rate']:.1f}% ({metrics['winning_trades']}/{metrics['total_trades']})",
        f"- **False Positive Rate:** {metrics['false_positive_rate']:.1f}%",
        ""
    ]
    
    return "\n".join(lines)


def build_alert(state, params):
    """Build alert text if critical thresholds are breached."""
    metrics = calculate_metrics(state)
    alerts = []
    
    # Alert if unrealized losses exceed threshold
    if metrics['unrealized_pnl'] < -1000:
        alerts.append(f"⚠️ Unrealized losses exceed $1,000: ${metrics['unrealized_pnl']:,.2f}")
    
    # Alert if capital tied in losing positions is high
    if metrics['capital_tied_losing'] > 5000:
        alerts.append(f"⚠️ Capital tied in losing positions: ${metrics['capital_tied_losing']:,.2f}")
    
    # Alert if win rate is very low
    if metrics['total_trades'] >= 10 and metrics['win_rate'] < 30:
        alerts.append(f"⚠️ Win rate below 30%: {metrics['win_rate']:.1f}%")
    
    if alerts:
        return "\n".join(alerts)
    return None


def generate_report(state_path="data/paper_state.json", params_path="data/paper_params.json"):
    """Generate the complete paper report."""
    state = load_paper_state(state_path)
    params = load_params(params_path)
    
    dashboard = build_dashboard(state, params)
    alert = build_alert(state, params)
    
    if alert:
        dashboard += f"\n\n## Alerts\n{alert}\n"
    
    return dashboard


if __name__ == "__main__":
    report = generate_report()
    print(report)
