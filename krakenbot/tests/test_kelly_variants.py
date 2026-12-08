"""Tests for krakenbot/evolve/kelly_variants.py (jobs #5120/#5585/#6027, paper only)."""

import json
import math

import pytest

from krakenbot.evolve.kelly_variants import (
    analyse,
    classic_kelly,
    fractional,
    growth,
    load_paper_returns,
    main,
    optimal_fraction,
    shrunk_fraction,
)

EDGE = [0.10, -0.05] * 20          # win rate 0.5, payoff 2:1 -> classic Kelly 0.25
NO_EDGE = [0.05, -0.05] * 20
LOSING = [0.02, -0.06] * 20


def test_growth_zero_fraction_is_zero():
    assert growth(0.0, EDGE) == 0.0


def test_growth_wipeout_is_minus_inf():
    assert growth(1.0, [-1.0, 0.5]) == float("-inf")


def test_classic_kelly_matches_formula():
    assert classic_kelly(EDGE) == pytest.approx(0.25)
    assert classic_kelly(LOSING) == 0.0
    assert classic_kelly([0.1, 0.2]) == 1.0
    assert classic_kelly([]) == 0.0


def test_optimal_fraction_is_the_grid_maximum():
    f, g = optimal_fraction(EDGE, f_max=1.0, steps=400)
    assert f > 0 and g > 0
    assert g == pytest.approx(growth(f, EDGE))
    # every other grid point does no better
    assert all(growth(k / 400, EDGE) <= g + 1e-12 for k in range(401))
    # with a 2:1 payoff and 50% wins the unconstrained optimum is above 1, so it caps at f_max
    assert f == 1.0


def test_optimal_fraction_interior_optimum():
    mixed = [0.10, -0.10] * 6 + [0.10] * 2 + [-0.10] * 1  # modest edge, interior optimum
    f, _ = optimal_fraction(mixed, f_max=5.0, steps=500)
    assert 0 < f < 5.0
    assert growth(f, mixed) >= growth(f * 0.8, mixed)
    assert growth(f, mixed) >= growth(f * 1.2, mixed)


def test_optimal_fraction_zero_without_edge():
    assert optimal_fraction(NO_EDGE)[0] == 0.0
    assert optimal_fraction(LOSING)[0] == 0.0


def test_fractional_scaling_and_validation():
    assert fractional(0.4, 0.5) == pytest.approx(0.2)
    with pytest.raises(ValueError):
        fractional(0.4, 1.5)


def test_shrunk_not_above_optimal_and_deterministic():
    noisy = [0.04, -0.03, 0.05, -0.04, 0.03, -0.02, 0.06, -0.05] * 3
    f, _ = optimal_fraction(noisy, steps=100)
    s = shrunk_fraction(noisy, n_boot=60)
    assert 0.0 <= s <= 1.0
    assert s <= f + 0.1  # a low quantile of resampled optima sits at or near the point estimate or below
    assert s == shrunk_fraction(noisy, n_boot=60)


def test_shrunk_zero_when_edge_is_noise():
    assert shrunk_fraction([0.03, -0.03] * 15, n_boot=60) == 0.0


def test_empty_inputs_rejected():
    with pytest.raises(ValueError):
        optimal_fraction([])
    with pytest.raises(ValueError):
        shrunk_fraction([])


def test_analyse_keys():
    a = analyse(EDGE)
    assert a["trades"] == 40 and a["half_optimal_f"] == pytest.approx(a["optimal_f"] / 2)
    assert math.isfinite(a["growth_at_optimal"])


def test_load_paper_returns_and_cli(tmp_path, capsys):
    ev = [
        {"ts": 1, "event": "PAPER_POSITION", "pair": "A", "entry": 10.0, "qty": 5.0},
        {"ts": 2, "event": "PAPER_EXIT", "pair": "A", "pnl": 5.0},
        {"ts": 3, "event": "PAPER_EXIT", "pair": "B", "pnl": 1.0},
    ]
    p = tmp_path / "j.jsonl"
    p.write_text("\n".join(json.dumps(e) for e in ev) + "\nnot json\n")
    assert load_paper_returns(str(p)) == [0.1]
    assert main(["--journal", str(p)]) == 0
    assert json.loads(capsys.readouterr().out)["paper_journal"]["trades"] == 1


def test_sweep_counts_edges(tmp_path):
    from krakenbot.evolve.kelly_variants import sweep

    up = [100 + i * 0.5 + (3 if i % 7 == 0 else 0) * ((i // 7) % 2) for i in range(400)]
    p = tmp_path / "x_15.csv"
    p.write_text("time,open,high,low,close,volume\n" + "\n".join(
        f"{i},{c},{c},{c},{c},1" for i, c in enumerate(up)))
    out = sweep([str(p)])
    assert out["candidates"] in (0, 1)
    assert out["shrunk_f_positive"] <= out["optimal_f_positive"] <= out["candidates"]
