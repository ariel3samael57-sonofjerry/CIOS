"""Paper trade journal utilities for Krakenbot.
Provides CSV export of in‑memory trade records for offline analysis.
All operations are local and do not require network access.
"""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Iterable, Mapping, Sequence

__all__: Sequence[str] = ("export_trades_to_csv",)


def _format_timestamp(ts: int | float | str) -> str:
    """Return an ISO‑8601 timestamp string.

    The function accepts a Unix epoch (seconds) as ``int``/``float`` or an
    already formatted string.  If a numeric value is supplied it is converted
    to UTC and formatted with ``datetime.utcfromtimestamp``.
    """
    if isinstance(ts, (int, float)):
        return datetime.utcfromtimestamp(ts).isoformat() + "Z"
    return str(ts)


def export_trades_to_csv(
    trades: Iterable[Mapping[str, object]],
    file_path: str | Path,
    *,
    fieldnames: Sequence[str] | None = None,
) -> None:
    """Write *trades* to *file_path* as a CSV file.

    ``trades`` is an iterable of mapping objects (e.g., dicts) containing trade
    data.  By default the exporter uses a minimal set of columns:
    ``timestamp, side, price, amount, fee``.  Callers may supply a custom
    ``fieldnames`` sequence to control column order or include additional data.
    The function creates parent directories as needed and overwrites any
    existing file.
    """
    default_fields: Sequence[str] = ("timestamp", "side", "price", "amount", "fee")
    cols = list(fieldnames) if fieldnames is not None else list(default_fields)

    path = Path(file_path)
    if not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=cols)
        writer.writeheader()
        for trade in trades:
            row = {key: trade.get(key) for key in cols}
            if "timestamp" in row and row["timestamp"] is not None:
                row["timestamp"] = _format_timestamp(row["timestamp"])
            writer.writerow(row)
