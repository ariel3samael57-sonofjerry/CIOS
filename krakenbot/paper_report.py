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


import json
import os
from datetime import datetime, timezone

try:  # package import (krakenbot.paper_report) or script/direct import
    from .drawdown_duration import equity_series, format_duration, max_drawdown_duration
except ImportError:
    from drawdown_duration import equity_series, format_duration, max_drawdown_duration


def load_state(path="data/paper_state.json"):
    if not os.path.exists(path):
        return {}
    with open(path, "r") as f:
        return json.load(f)


def load_journal(path="data/paper_journal.jsonl"):
    if not os.path.exists(path):
        return []
    entries = []
    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return entries


def compute_metrics(state, journal):
    equity = state.get("equity", 100000.0)
    initial_equity = state.get("initial_equity", 100000.0)
    drawdown = 0.0
    if initial_equity > 0:
        drawdown = (initial_equity - equity) / initial_equity * 100.0

    trades = [e for e in journal if e.get("type") == "trade"]
    wins = [t for t in trades if t.get("pnl", 0) > 0]
    losses = [t for t in trades if t.get("pnl", 0) <= 0]
    total_trades = len(trades)
    win_rate = (len(wins) / total_trades * 100.0) if total_trades > 0 else 0.0

    fees = sum(t.get("fees", 0.0) for t in trades)

    open_positions = state.get("open_positions", [])

    dd_dur = {"bars": 0, "seconds": None, "ongoing": False, "depth": 0.0}
    ts_list, eq_list = equity_series(state, journal)
    if len(eq_list) >= 2:
        dd_dur = max_drawdown_duration(eq_list, ts_list)

    return {
        "equity": equity,
        "initial_equity": initial_equity,
        "drawdown_pct": drawdown,
        "total_trades": total_trades,
        "win_rate_pct": win_rate,
        "wins": len(wins),
        "losses": len(losses),
        "fees": fees,
        "open_positions": open_positions,
        "max_dd_duration": dd_dur,
    }


def build_dashboard_md(state, journal):
    metrics = compute_metrics(state, journal)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    lines = [
        "# Kraken Paper Trading Dashboard",
        f"**Generated:** {now}",
        "",
        "## Equity",
        f"- Current: ${metrics['equity']:,.2f}",
        f"- Initial: ${metrics['initial_equity']:,.2f}",
        f"- Drawdown: {metrics['drawdown_pct']:.2f}%",
        "- Max drawdown duration: "
        + format_duration(metrics["max_dd_duration"]["seconds"], metrics["max_dd_duration"]["bars"])
        + (" (ongoing)" if metrics["max_dd_duration"]["ongoing"] else ""),
        "",
        "## Performance",
        f"- Total Trades: {metrics['total_trades']}",
        f"- Win Rate: {metrics['win_rate_pct']:.2f}%",
        f"- Wins: {metrics['wins']}",
        f"- Losses: {metrics['losses']}",
        f"- Total Fees: ${metrics['fees']:,.2f}",
        "",
        "## Open Positions",
    ]

    if metrics["open_positions"]:
        for pos in metrics["open_positions"]:
            symbol = pos.get("symbol", "UNKNOWN")
            side = pos.get("side", "UNKNOWN")
            qty = pos.get("qty", 0)
            entry = pos.get("entry_price", 0)
            lines.append(f"- {symbol} {side} {qty} @ ${entry:,.2f}")
    else:
        lines.append("- None")

    lines.append("")
    lines.append("---")
    lines.append("*Paper mode only. No live orders.*")

    return "\n".join(lines)


def build_alert_text(state, journal, drawdown_threshold=5.0, guard_incident=False):
    metrics = compute_metrics(state, journal)
    alerts = []

    if metrics["drawdown_pct"] >= drawdown_threshold:
        alerts.append(
            f"ALERT: Drawdown {metrics['drawdown_pct']:.2f}% exceeds threshold {drawdown_threshold}%"
        )

    if guard_incident:
        alerts.append("ALERT: PaperGuard incident detected")

    if not alerts:
        return ""

    return "\n".join(alerts)


def generate_drawdown_report(
    state_path="data/paper_state.json",
    journal_path="data/paper_journal.jsonl",
    drawdown_threshold=5.0,
    guard_incident=False,
):
    state = load_state(state_path)
    journal = load_journal(journal_path)

    dashboard_md = build_dashboard_md(state, journal)
    alert_text = build_alert_text(state, journal, drawdown_threshold, guard_incident)

    return {
        "dashboard_md": dashboard_md,
        "alert_text": alert_text,
    }


if __name__ == "__main__":
    result = generate_drawdown_report()
    print(result["dashboard_md"])
    if result["alert_text"]:
        print("\n--- ALERTS ---")
        print(result["alert_text"])
