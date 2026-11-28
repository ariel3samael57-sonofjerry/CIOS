#!/usr/bin/env python3
"""
backtest_summary.py – Generate a PDF summary of a backtest run.

The script expects a JSON file describing the backtest results and
produces a LaTeX document that is compiled to PDF using the system
`pdflatex` command.  The resulting PDF is written to the path given by
the caller and can be stored in the CIOS Drive repository.

Usage (example):
    python3 backtest_summary.py results.json summary.pdf

The JSON format is deliberately simple to keep the tool lightweight:
{
    "title": "My Strategy Backtest",
    "date": "2026-11-27",
    "metrics": {
        "total_return": 12.5,
        "sharpe_ratio": 1.34,
        "max_drawdown": -8.2
    },
    "trades": [
        {"time": "2026-01-01T00:00:00Z", "symbol": "BTC", "side": "buy", "size": 0.1, "price": 30000},
        {"time": "2026-01-02T00:00:00Z", "symbol": "BTC", "side": "sell", "size": 0.1, "price": 31000}
    ]
}

Only standard library modules are used; no external network calls are made.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

LATEX_TEMPLATE = r"""
\documentclass{article}
\usepackage[margin=1in]{geometry}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{hyperref}
\title{{{title}}}
\date{{{date}}}
\begin{document}
\maketitle
\section*{Metrics}
\begin{tabular}{lr}
\toprule
Metric & Value \\
\midrule
Total Return (\%) & {total_return:.2f} \\
Sharpe Ratio & {sharpe_ratio:.2f} \\
Max Drawdown (\%) & {max_drawdown:.2f} \\
\bottomrule
\end{tabular}

\section*{Trades}
\begin{longtable}{lllll}
\toprule
Time & Symbol & Side & Size & Price \\
\midrule
{trades_rows}
\bottomrule
\end{longtable}
\end{document}
"""

def _render_trades(trades):
    rows = []
    for t in trades:
        rows.append(
            f"{t.get('time','')} & {t.get('symbol','')} & {t.get('side','')} & "
            f"{t.get('size','')} & {t.get('price','')} \\\\"
        )
    return "\n".join(rows)

def generate_summary(json_path: str, pdf_path: str) -> None:
    """Read backtest JSON, create LaTeX, compile to PDF."""
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    metrics = data.get("metrics", {})
    latex = LATEX_TEMPLATE.format(
        title=data.get("title", "Backtest Summary"),
        date=data.get("date", ""),
        total_return=metrics.get("total_return", 0.0),
        sharpe_ratio=metrics.get("sharpe_ratio", 0.0),
        max_drawdown=metrics.get("max_drawdown", 0.0),
        trades_rows=_render_trades(data.get("trades", [])),
    )

    # Write LaTeX to a temporary directory
    with tempfile.TemporaryDirectory() as tmpdir:
        tex_path = Path(tmpdir) / "summary.tex"
        tex_path.write_text(latex, encoding="utf-8")

        # Run pdflatex twice to resolve references
        for _ in range(2):
            subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", str(tex_path)],
                cwd=tmpdir,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )

        pdf_src = Path(tmpdir) / "summary.pdf"
        Path(pdf_path).parent.mkdir(parents=True, exist_ok=True)
        pdf_src.replace(pdf_path)

def _main():
    if len(sys.argv) != 3:
        print("Usage: backtest_summary.py <input.json> <output.pdf>", file=sys.stderr)
        sys.exit(1)
    generate_summary(sys.argv[1], sys.argv[2])

if __name__ == "__main__":
    _main()
```
