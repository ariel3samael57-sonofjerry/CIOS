#!/usr/bin/env python3

"""
Simple paper‑only backtest report generator.
Reads JSON array of result objects from stdin and writes a Markdown
report to stdout. Each result should contain:
  - name: strategy name
  - trades: total number of trades
  - profit: total profit (float)
  - win_rate: percentage of winning trades
The report includes a summary table and per‑strategy sections.
"""

import sys
import json

def _format_number(value):
    """Format numbers with minimal trailing zeros."""
    if isinstance(value, int):
        return str(value)
    return ('{:.2f}'.format(value)).rstrip('0').rstrip('.')

def generate_markdown_report(results):
    """Return a Markdown string summarising the backtest results."""
    lines = []
    lines.append("## Backtest Report")
    lines.append("")
    # Summary table header
    header = "| Strategy | Trades | Profit | Win Rate |"
    separator = "|---|---|---|---|"
    lines.append(header)
    lines.append(separator)
    for r in results:
        name = r.get("name", "N/A")
        trades = _format_number(r.get("trades", 0))
        profit = _format_number(r.get("profit", 0.0))
        win = _format_number(r.get("win_rate", 0.0)) + "%"
        lines.append(f"| {name} | {trades} | {profit} | {win} |")
    lines.append("")
    # Detailed sections
    for r in results:
        name = r.get("name", "N/A")
        lines.append(f"### {name}")
        lines.append("")
        for key, val in r.items():
            if key == "name":
                continue
            lines.append(f"- **{key.replace('_', ' ').title()}**: {_format_number(val)}")
        lines.append("")
    return "\n".join(lines)

def main():
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError as e:
        sys.stderr.write(f"Invalid JSON input: {e}\\n")
        sys.exit(1)
    if not isinstance(data, list):
        sys.stderr.write("Expected a JSON array of result objects.\\n")
        sys.exit(1)
    report = generate_markdown_report(data)
    sys.stdout.write(report + "\\n")

if __name__ == "__main__":
    main()

