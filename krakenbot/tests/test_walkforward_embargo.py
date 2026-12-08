"""Tests for krakenbot/evolve/walkforward_embargo.py (jobs #4668/#5713, paper only)."""

import json

import pytest

from krakenbot.evolve.walkforward_embargo import (
    assert_no_leak,
    embargo_splits,
    main,
    oos_folds,
    oos_report,
)


def test_splits_shape_and_gap():
    sp = embargo_splits(1000, n_folds=4, embargo=20)
    assert len(sp) == 4
    for train_end, start, end in sp:
        assert start - train_end == 20 and end - start == 100
    assert sp[-1][2] == 1000


def test_test_blocks_are_contiguous_and_disjoint():
    sp = embargo_splits(1000, n_folds=4, embargo=0)
    assert [s[2] for s in sp[:-1]] == [s[1] for s in sp[1:]]


def test_train_grows_anchored():
    sp = embargo_splits(1000, 4, 10)
    assert [s[0] for s in sp] == sorted(s[0] for s in sp) and sp[0][0] > 0


def test_no_leak_check_passes_and_fails():
    assert_no_leak(embargo_splits(1000, 3, 15), 15)
    with pytest.raises(AssertionError):
        assert_no_leak([(100, 105, 150)], 10)


@pytest.mark.parametrize("kw", [{"n_folds": 0}, {"embargo": -1}, {"test_frac": 1.0}])
def test_bad_arguments(kw):
    with pytest.raises(ValueError):
        embargo_splits(1000, **kw)


def test_embargo_too_big_raises():
    with pytest.raises(ValueError):
        embargo_splits(100, 2, embargo=500)


def _closes(n=600):
    import math

    return [100 + 10 * math.sin(i / 15) + 0.02 * i for i in range(n)]


def test_oos_folds_returns_pair_and_score():
    out = oos_folds(_closes(), embargo=0, n_folds=3)
    assert len(out) == 3 and all(len(f["pair"]) == 2 for f in out)


def _csv(tmp_path):
    p = tmp_path / "x.csv"
    lines = ["ts,open,high,low,close,vwap,volume,count"]
    lines += [f"{i},{c},{c},{c},{c},{c},1,1" for i, c in enumerate(_closes())]
    p.write_text("\n".join(lines) + "\n")
    return str(p)


def test_report_and_cli(tmp_path, capsys):
    path = _csv(tmp_path)
    r = oos_report([path], embargo=20, n_folds=3)
    assert r["files"] == 1 and r["folds"] == 3
    assert 0.0 <= r["pair_changed_share"] <= 1.0
    assert main([path, "--embargo", "20", "--folds", "3"]) == 0
    assert json.loads(capsys.readouterr().out)["folds"] == 3
