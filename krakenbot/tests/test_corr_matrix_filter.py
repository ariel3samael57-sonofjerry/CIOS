"""corr matrix filter tests (paper only)."""

import pytest

from krakenbot.paper_policy import corr_matrix_ok
from krakenbot.evolve.genome import corr_genes


def test_corr_matrix_ok_defaults():
    assert corr_matrix_ok({}, 0.8) is True
    assert corr_matrix_ok({"corr_max": 0.8}, 0.8) is True


def test_corr_matrix_ok_rejects_over_one():
    with pytest.raises(ValueError):
        corr_matrix_ok({"corr_max": 1.1}, 0.8)


def test_corr_genes_import():
    g = corr_genes()
    assert "corr_max" in g
    assert g["corr_max"] <= 1.0
