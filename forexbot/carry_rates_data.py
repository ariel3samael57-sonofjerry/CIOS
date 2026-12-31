#!/usr/bin/env python3
"""
Carry rates data loader with swap-cost model.
Loads rate differentials and swap costs from CSV/JSON, validates freshness and breadth,
computes per-pair net carry. Stdlib only.
"""
import csv
import json
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional


MAJOR_PAIRS = {
    "EURUSD", "GBPUSD", "USDJPY", "USDCHF",
    "AUDUSD", "USDCAD", "NZDUSD"
}

DEFAULT_MAX_AGE_DAYS = 7
DEFAULT_MIN_SPREAD_BPS = 5.0


class CarryRatesError(Exception):
    """Raised on missing, stale, or invalid carry data."""
    pass


def load_carry_data(
    path: str,
    max_age_days: int = DEFAULT_MAX_AGE_DAYS,
    min_spread_bps: float = DEFAULT_MIN_SPREAD_BPS
) -> Dict[str, Dict[str, float]]:
    """
    Load carry rates from CSV or JSON file.

    Expected columns/keys per row:
      pair, rate_long, rate_short, swap_long, swap_short, spread_bps, timestamp

    Returns dict: pair -> {rate_long, rate_short, swap_long, swap_short,
                           spread_bps, timestamp, net_carry_long, net_carry_short}
    Raises CarryRatesError on missing file, stale data, or validation failure.
    """
    if not os.path.exists(path):
        raise CarryRatesError(f"Carry data file not found: {path}")

    ext = os.path.splitext(path)[1].lower()
    rows: List[Dict[str, str]] = []

    if ext == ".csv":
        with open(path, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)
    elif ext == ".json":
        with open(path, "r") as f:
            data = json.load(f)
            if isinstance(data, list):
                rows = data
            elif isinstance(data, dict) and "rows" in data:
                rows = data["rows"]
            else:
                raise CarryRatesError("JSON must be a list of objects or {rows: [...]}")
    else:
        raise CarryRatesError(f"Unsupported file format: {ext} (use .csv or .json)")

    if not rows:
        raise CarryRatesError("No data rows found in file")

    now = datetime.utcnow()
    cutoff = now - timedelta(days=max_age_days)
    result: Dict[str, Dict[str, float]] = {}
    seen_pairs = set()

    for i, row in enumerate(rows):
        try:
            pair = row["pair"].strip().upper()
            rate_long = float(row["rate_long"])
            rate_short = float(row["rate_short"])
            swap_long = float(row["swap_long"])
            swap_short = float(row["swap_short"])
            spread_bps = float(row["spread_bps"])
            ts_str = row["timestamp"]
            ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
        except (KeyError, ValueError) as e:
            raise CarryRatesError(f"Row {i}: invalid or missing field: {e}")

        if ts < cutoff:
            raise CarryRatesError(f"Row {i} ({pair}): stale data, timestamp {ts_str} older than {max_age_days} days")

        if pair in seen_pairs:
            raise CarryRatesError(f"Duplicate pair in data: {pair}")
        seen_pairs.add(pair)

        net_carry_long = rate_long - swap_long
        net_carry_short = rate_short - swap_short

        result[pair] = {
            "rate_long": rate_long,
            "rate_short": rate_short,
            "swap_long": swap_long,
            "swap_short": swap_short,
            "spread_bps": spread_bps,
            "timestamp": ts.timestamp(),
            "net_carry_long": net_carry_long,
            "net_carry_short": net_carry_short,
        }

    major_present = [p for p in MAJOR_PAIRS if p in result]
    if len(major_present) < 4:
        raise CarryRatesError(f"Insufficient major pairs: found {len(major_present)}/7")

    valid_non_major = 0
    for pair, data in result.items():
        if pair not in MAJOR_PAIRS and data["spread_bps"] >= min_spread_bps:
            valid_non_major += 1

    if valid_non_major == 0 and len(result) == len(major_present):
        raise CarryRatesError("No non-major pairs with sufficient spread; breadth validation failed")

    return result


def compute_net_carry(data: Dict[str, Dict[str, float]], pair: str, side: str) -> float:
    """
    Return net carry for a pair and side ('long' or 'short').
    Raises KeyError if pair or side not found.
    """
    key = f"net_carry_{side}"
    return data[pair][key]


def _seed_rows() -> List[Dict[str, str]]:
    """Seeded test rows covering majors and minors with varying spreads."""
    base_ts = datetime.utcnow().isoformat() + "Z"
    return [
        {"pair": "EURUSD", "rate_long": 0.035, "rate_short": -0.038, "swap_long": -0.0012, "swap_short": 0.0008, "spread_bps": 1.2, "timestamp": base_ts},
        {"pair": "GBPUSD", "rate_long": 0.042, "rate_short": -0.045, "swap_long": -0.0015, "swap_short": 0.0010, "spread_bps": 1.5, "timestamp": base_ts},
        {"pair": "USDJPY", "rate_long": -0.010, "rate_short": 0.008, "swap_long": 0.0005, "swap_short": -0.0003, "spread_bps": 1.0, "timestamp": base_ts},
        {"pair": "USDCHF", "rate_long": 0.015, "rate_short": -0.018, "swap_long": -0.0008, "swap_short": 0.0006, "spread_bps": 1.8, "timestamp": base_ts},
        {"pair": "AUDUSD", "rate_long": 0.038, "rate_short": -0.041, "swap_long": -0.0020, "swap_short": 0.0015, "spread_bps": 2.0, "timestamp": base_ts},
        {"pair": "USDCAD", "rate_long": 0.028, "rate_short": -0.031, "swap_long": -0.0010, "swap_short": 0.0007, "spread_bps": 1.6, "timestamp": base_ts},
        {"pair": "NZDUSD", "rate_long": 0.045, "rate_short": -0.048, "swap_long": -0.0022, "swap_short": 0.0018, "spread_bps": 2.2, "timestamp": base_ts},
        {"pair": "EURGBP", "rate_long": 0.012, "rate_short": -0.015, "swap_long": -0.0005, "swap_short": 0.0004, "spread_bps": 3.5, "timestamp": base_ts},
        {"pair": "EURJPY", "rate_long": 0.025, "rate_short": -0.028, "swap_long": -0.0018, "swap_short": 0.0012, "spread_bps": 4.0, "timestamp": base_ts},
        {"pair": "GBPJPY", "rate_long": 0.032, "rate_short": -0.035, "swap_long": -0.0025, "swap_short": 0.0020, "spread_bps": 5.0, "timestamp": base_ts},
    ]


def _write_test_file(path: str, rows: List[Dict[str, str]]) -> None:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".csv":
        with open(path, "w", newline="") as f:
            fieldnames = ["pair", "rate_long", "rate_short", "swap_long", "swap_short", "spread_bps", "timestamp"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
    elif ext == ".json":
        with open(path, "w") as f:
            json.dump(rows, f, indent=2)
    else:
        raise ValueError("Test file must be .csv or .json")


def run_self_test() -> None:
    """Run self-test on seeded data; prints results and asserts correctness."""
    import tempfile

    rows = _seed_rows()

    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as tf:
        csv_path = tf.name
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as tf:
        json_path = tf.name

    try:
        _write_test_file(csv_path, rows)
        _write_test_file(json_path, rows)

        for label, path in [("CSV", csv_path), ("JSON", json_path)]:
            data = load_carry_data(path)
            print(f"[{label}] Loaded {len(data)} pairs")

            for pair in ["EURUSD", "GBPUSD", "USDJPY", "EURGBP", "GBPJPY"]:
                d = data[pair]
                net_long = d["net_carry_long"]
                net_short = d["net_carry_short"]
                print(f"  {pair}: net_long={net_long:.6f}, net_short={net_short:.6f}, spread_bps={d['spread_bps']:.1f}")

            assert "EURUSD" in data and "GBPJPY" in data
            assert abs(data["EURUSD"]["net_carry_long"] - (0.035 - (-0.0012))) < 1e-9
            assert abs(data["EURUSD"]["net_carry_short"] - (-0.038 - 0.0008)) < 1e-9
            assert abs(data["GBPJPY"]["net_carry_long"] - (0.032 - (-0.0025))) < 1e-9

        print("Self-test PASSED")

    finally:
        for p in (csv_path, json_path):
            try:
                os.unlink(p)
            except OSError:
                pass


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
        sys.exit(0)

    if len(sys.argv) != 2:
        print("Usage: python carry_rates_data.py <path.csv|path.json> [--self-test]", file=sys.stderr)
        sys.exit(2)

    try:
        data = load_carry_data(sys.argv[1])
        for pair, d in sorted(data.items()):
            print(f"{pair}: net_long={d['net_carry_long']:.6f}, net_short={d['net_carry_short']:.6f}, spread_bps={d['spread_bps']:.1f}")
    except CarryRatesError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
