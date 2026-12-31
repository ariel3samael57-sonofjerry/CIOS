#!/usr/bin/env python3
"""
Walk-forward out-of-sample harness for ensemble evaluation.
Paper-only, propose-only, deterministic splitting with multiple-testing correction.
"""
from __future__ import annotations
import hashlib
import json
import math
import random
import sys
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class Row:
    """Plain row data container."""
    timestamp: int
    features: Dict[str, float]
    target: float
    meta: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Split:
    """Train/test split indices."""
    train_indices: Tuple[int, ...]
    test_indices: Tuple[int, ...]
    fold_id: int
    seed: int


@dataclass(frozen=True)
class VariantResult:
    """Result for a single variant on a single fold."""
    variant_id: str
    fold_id: int
    train_score: float
    test_score: float
    n_train: int
    n_test: int


@dataclass(frozen=True)
class CorrectedResult:
    """Multiple-testing corrected result."""
    variant_id: str
    mean_test_score: float
    std_test_score: float
    corrected_p_value: float
    significant: bool
    n_folds: int


def deterministic_seed(base_seed: int, *components: Any) -> int:
    """Generate deterministic seed from base seed and components."""
    h = hashlib.sha256()
    h.update(str(base_seed).encode())
    for c in components:
        h.update(str(c).encode())
    return int.from_bytes(h.digest()[:8], "little")


def walk_forward_splits(
    n_rows: int,
    n_folds: int,
    train_ratio: float = 0.7,
    gap: int = 0,
    seed: int = 42,
) -> List[Split]:
    """
    Generate walk-forward splits with reproducible seeding.
    No in-sample leakage: test indices always strictly after train indices.
    """
    if n_rows < 2:
        raise ValueError("need at least 2 rows")
    if n_folds < 1:
        raise ValueError("need at least 1 fold")
    if not 0 < train_ratio < 1:
        raise ValueError("train_ratio must be in (0, 1)")

    splits = []
    fold_size = n_rows // (n_folds + 1)
    if fold_size < 1:
        fold_size = 1

    for fold in range(n_folds):
        fold_seed = deterministic_seed(seed, "fold", fold)
        rng = random.Random(fold_seed)

        # Walk-forward: each fold starts after previous
        start = fold * fold_size
        end = min(start + fold_size, n_rows - 1)
        if end <= start:
            break

        n_train = int((end - start) * train_ratio)
        if n_train < 1:
            n_train = 1

        train_end = start + n_train
        test_start = train_end + gap
        test_end = end

        if test_start >= test_end:
            continue

        train_indices = tuple(range(start, train_end))
        test_indices = tuple(range(test_start, test_end))

        # Verify no overlap
        assert set(train_indices).isdisjoint(test_indices), "leakage detected"
        assert max(train_indices) < min(test_indices), "temporal leakage"

        splits.append(Split(
            train_indices=train_indices,
            test_indices=test_indices,
            fold_id=fold,
            seed=fold_seed,
        ))

    return splits


def post_cutoff_filter(
    rows: Sequence[Row],
    cutoff_timestamp: int,
    feature_fn: Callable[[Row], Dict[str, float]],
) -> List[Row]:
    """
    Filter rows to post-cutoff only for live-paper handling.
    LLM features computed only on post-cutoff data.
    """
    filtered = []
    for row in rows:
        if row.timestamp >= cutoff_timestamp:
            # Recompute features without lookahead
            new_features = feature_fn(row)
            filtered.append(Row(
                timestamp=row.timestamp,
                features=new_features,
                target=row.target,
                meta={**row.meta, "post_cutoff": True},
            ))
    return filtered


def bonferroni_correction(p_values: List[float], alpha: float = 0.05) -> List[float]:
    """Bonferroni multiple-testing correction."""
    m = len(p_values)
    if m == 0:
        return []
    return [min(p * m, 1.0) for p in p_values]


def benjamini_hochberg_correction(p_values: List[float], alpha: float = 0.05) -> List[float]:
    """Benjamini-Hochberg FDR correction."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = list(enumerate(p_values))
    indexed.sort(key=lambda x: x[1])
    corrected = [0.0] * m
    for rank, (idx, p) in enumerate(indexed, 1):
        corrected[idx] = min(p * m / rank, 1.0)
    # Monotonicity
    for i in range(m - 2, -1, -1):
        if corrected[i] > corrected[i + 1]:
            corrected[i] = corrected[i + 1]
    return corrected


def evaluate_variant(
    variant_id: str,
    rows: Sequence[Row],
    splits: List[Split],
    train_fn: Callable[[Sequence[Row]], Any],
    predict_fn: Callable[[Any, Sequence[Row]], List[float]],
    score_fn: Callable[[List[float], List[float]], float],
) -> List[VariantResult]:
    """Evaluate a single variant across all folds."""
    results = []
    for split in splits:
        train_rows = [rows[i] for i in split.train_indices]
        test_rows = [rows[i] for i in split.test_indices]

        model = train_fn(train_rows)
        predictions = predict_fn(model, test_rows)
        targets = [r.target for r in test_rows]

        train_preds = predict_fn(model, train_rows)
        train_targets = [r.target for r in train_rows]

        train_score = score_fn(train_preds, train_targets)
        test_score = score_fn(predictions, targets)

        results.append(VariantResult(
            variant_id=variant_id,
            fold_id=split.fold_id,
            train_score=train_score,
            test_score=test_score,
            n_train=len(train_rows),
            n_test=len(test_rows),
        ))
    return results


def correct_multiple_testing(
    variant_results: Dict[str, List[VariantResult]],
    correction: str = "bonferroni",
    alpha: float = 0.05,
) -> List[CorrectedResult]:
    """Apply multiple-testing correction across variants."""
    variant_ids = list(variant_results.keys())
    n_variants = len(variant_ids)

    # Compute per-variant mean test score and p-value (one-sample t-test vs 0)
    p_values = []
    means = []
    stds = []

    for vid in variant_ids:
        scores = [r.test_score for r in variant_results[vid]]
        n = len(scores)
        if n < 2:
            p_values.append(1.0)
            means.append(scores[0] if scores else 0.0)
            stds.append(0.0)
            continue
        mean = sum(scores) / n
        var = sum((x - mean) ** 2 for x in scores) / (n - 1)
        std = math.sqrt(var) if var > 0 else 0.0
        # t-statistic for mean > 0
        t_stat = mean / (std / math.sqrt(n)) if std > 0 else 0.0
        # Two-tailed p-value approximation
        p = 2 * (1 - 0.5 * (1 + math.erf(abs(t_stat) / math.sqrt(2))))
        p_values.append(p)
        means.append(mean)
        stds.append(std)

    if correction == "bonferroni":
        corrected_p = bonferroni_correction(p_values, alpha)
    elif correction == "benjamini_hochberg":
        corrected_p = benjamini_hochberg_correction(p_values, alpha)
    else:
        raise ValueError(f"unknown correction: {correction}")

    results = []
    for i, vid in enumerate(variant_ids):
        results.append(CorrectedResult(
            variant_id=vid,
            mean_test_score=means[i],
            std_test_score=stds[i],
            corrected_p_value=corrected_p[i],
            significant=corrected_p[i] < alpha,
            n_folds=len(variant_results[vid]),
        ))
    return results


def run_walk_forward(
    rows: Sequence[Row],
    variants: Dict[str, Tuple[Callable, Callable]],
    score_fn: Callable[[List[float], List[float]], float],
    n_folds: int = 5,
    train_ratio: float = 0.7,
    gap: int = 0,
    seed: int = 42,
    correction: str = "bonferroni",
    alpha: float = 0.05,
    cutoff_timestamp: Optional[int] = None,
    feature_fn: Optional[Callable[[Row], Dict[str, float]]] = None,
) -> Tuple[List[Split], Dict[str, List[VariantResult]], List[CorrectedResult]]:
    """
    Main entry point for walk-forward evaluation.
    Returns (splits, variant_results, corrected_results).
    """
    # Apply post-cutoff filter if specified
    if cutoff_timestamp is not None and feature_fn is not None:
        rows = post_cutoff_filter(rows, cutoff_timestamp, feature_fn)

    n_rows = len(rows)
    if n_rows < 2:
        raise ValueError("insufficient rows after filtering")

    splits = walk_forward_splits(n_rows, n_folds, train_ratio, gap, seed)
    if not splits:
        raise ValueError("no valid splits generated")

    variant_results = {}
    for variant_id, (train_fn, predict_fn) in variants.items():
        variant_results[variant_id] = evaluate_variant(
            variant_id, rows, splits, train_fn, predict_fn, score_fn
        )

    corrected = correct_multiple_testing(variant_results, correction, alpha)
    return splits, variant_results, corrected


# Self-test
def _self_test() -> None:
    # Deterministic seed test
    assert deterministic_seed(42, "a", "b") == deterministic_seed(42, "a", "b")
    assert deterministic_seed(42, "a") != deterministic_seed(43, "a")

    # Walk-forward splits test
    rows = [Row(i, {"x": float(i)}, float(i % 2)) for i in range(100)]
    splits = walk_forward_splits(100, 5, 0.7, 0, 42)
    assert len(splits) == 5
    for s in splits:
        assert max(s.train_indices) < min(s.test_indices)
        assert set(s.train_indices).isdisjoint(s.test_indices)

    # Identical seed gives identical splits
    splits2 = walk_forward_splits(100, 5, 0.7, 0, 42)
    assert [(s.train_indices, s.test_indices) for s in splits] == \
           [(s.train_indices, s.test_indices) for s in splits2]

    # Different seed gives different splits
    splits3 = walk_forward_splits(100, 5, 0.7, 0, 999)
    assert [(s.train_indices, s.test_indices) for s in splits] != \
           [(s.train_indices, s.test_indices) for s in splits3]

    # No leakage: in-sample rows never in out-of-sample
    all_train = set()
    all_test = set()
    for s in splits:
        all_train.update(s.train_indices)
        all_test.update(s.test_indices)
    assert all_train.isdisjoint(all_test), "leakage across folds"

    # Post-cutoff filter
    cutoff_rows = [Row(i, {"x": float(i)}, float(i % 2)) for i in range(10)]
    filtered = post_cutoff_filter(cutoff_rows, 5, lambda r: r.features)
    assert all(r.timestamp >= 5 for r in filtered)
    assert len(filtered) == 5

    # Multiple testing corrections
    pvals = [0.01, 0.02, 0.03, 0.04, 0.05]
    bonf = bonferroni_correction(pvals, 0.05)
    assert bonf == [0.05, 0.1, 0.15, 0.2, 0.25]
    bh = benjamini_hochberg_correction(pvals, 0.05)
    assert len(bh) == 5
    assert all(b <= 1.0 for b in bh)

    # Full pipeline test
    def dummy_train(train_rows):
        return sum(r.target for r in train_rows) / len(train_rows)

    def dummy_predict(model, test_rows):
        return [model] * len(test_rows)

    def mse(preds, targets):
        return sum((p - t) ** 2 for p, t in zip(preds, targets)) / len(preds)

    variants = {"v1": (dummy_train, dummy_predict)}
    splits, vresults, corrected = run_walk_forward(
        rows, variants, mse, n_folds=3, seed=123
    )
    assert len(splits) == 3
    assert "v1" in vresults
    assert len(corrected) == 1
    assert corrected[0].variant_id == "v1"

    print("All self-tests passed")


if __name__ == "__main__":
    _self_test()
