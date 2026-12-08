"""Tests for krakenbot/evolve/half_life_study.py (job #6128, paper only)."""

import json
import math
import random

import pytest

from krakenbot.evolve.half_life_study import (
    ar1_phi,
    half_life,
    lag1_autocorr,
    load_log_close,
    main,
    study,
)


def ar1(phi, n=2000, seed=1, sigma=1.0):
    rng = random.Random(seed)
    x = [0.0]
    for _ in range(n):
        x.append(phi * x[-1] + rng.gauss(0, sigma))
    return x


def test_ar1_phi_exact_on_noiseless_series():
    x = [8.0 * 0.9 ** i for i in range(30)]
    assert ar1_phi(x) == pytest.approx(0.9)
    assert half_life(x) == pytest.approx(-math.log(2) / math.log(0.9))


def test_half_life_recovers_noisy_ar1():
    assert half_life(ar1(0.95)) == pytest.approx(-math.log(2) / math.log(0.95), rel=0.35)
    assert half_life(ar1(0.5)) == pytest.approx(1.0, rel=0.35)


def test_none_for_trending_oscillating_short_or_constant():
    assert half_life([float(i) for i in range(50)]) is None            # phi = 1
    assert half_life([(-1.0) ** i * 2 for i in range(50)]) is None     # phi = -1
    assert half_life([1.0] * 5) is None
    assert ar1_phi([3.0] * 20) is None


def test_lag1_autocorr_signs():
    assert lag1_autocorr([(-1.0) ** i for i in range(40)]) < -0.9      # perfectly alternating
    assert lag1_autocorr([1.0] * 5 + [2.0] * 5 + [1.0] * 5 + [2.0] * 5) > 0.3
    assert lag1_autocorr([1.0] * 20) is None and lag1_autocorr([1.0]) is None


def write_csv(path, closes):
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [f"{i},1,1,1,{c},1,1,1" for i, c in enumerate(closes)]
    path.write_text("\n".join(rows + ["x,y"]))


def test_load_and_study_separate_mean_reverting_from_walks(tmp_path):
    rng = random.Random(4)
    paths = []
    for n in range(4):                       # mean reverting: price = exp(AR(1)) around 100
        x = ar1(0.9, 400, seed=n, sigma=0.01)
        write_csv(tmp_path / f"mr{n}.csv", [100 * math.exp(v) for v in x])
        paths.append(tmp_path / f"mr{n}.csv")
    for n in range(4):                       # random walks
        v, c = 0.0, []
        for _ in range(400):
            v += rng.gauss(0, 0.01)
            c.append(100 * math.exp(v))
        write_csv(tmp_path / f"rw{n}.csv", c)
        paths.append(tmp_path / f"rw{n}.csv")
    assert len(load_log_close(paths[0])) == 401   # the malformed row is skipped
    s = study(paths, short_bars=100)
    assert s["pairs"] == 8 and s["half_life_defined"] >= 4
    assert s["short_half_life_pairs"] >= 4
    assert s["short_mean_next_autocorr"] < 0.0                     # mean-reverting returns alternate in sign
    with pytest.raises(ValueError):
        study(paths, split=0.9)


def test_cli_and_short_files_skipped(tmp_path, capsys):
    write_csv(tmp_path / "tiny.csv", [1.0] * 20)
    write_csv(tmp_path / "ok.csv", [100 + (i % 7) for i in range(200)])
    assert main([str(tmp_path / "tiny.csv"), str(tmp_path / "ok.csv")]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["pairs"] == 1
