"""Tests for the ai.gen Solidity generator coverage tool (skynet.web3.coverage)."""

from skynet.web3.coverage import (
    ALL_CHECKS,
    Case,
    default_corpus,
    report,
    run_corpus,
    GOOD,
    SPEC,
)


def test_default_corpus_covers_every_registered_check():
    result = run_corpus(default_corpus())
    assert result.checks_missed == [], result.checks_missed
    assert result.coverage_pct == 100.0
    assert result.mismatched == []
    assert result.unknown_issues == []


def test_default_corpus_case_counts():
    result = run_corpus(default_corpus())
    assert result.total_cases == 23
    assert result.accepted == 10
    assert result.rejected == 13


def test_small_corpus_reports_missed_checks():
    result = run_corpus([Case("good-fenced", SPEC, GOOD, "accept")])
    assert result.coverage_pct < 100.0
    assert "empty-output" in result.checks_missed
    assert "tx-origin" in result.checks_missed
    assert "passthrough" not in result.checks_missed
    assert "fenced" in result.checks_missed
    assert "unbalanced-braces" in result.checks_missed
    assert result.mismatched == []


def test_expectation_mismatch_is_reported():
    result = run_corpus([Case("wrong-expectation", SPEC, GOOD, "reject")])
    assert result.mismatched == ["wrong-expectation"]
    assert result.per_case[0].outcome == "accepted"
    assert result.per_case[0].expected == "rejected"
    assert result.per_case[0].matched is False


def test_medium_lint_findings_do_not_reject():
    result = run_corpus(default_corpus())
    by_name = {c.name: c for c in result.per_case}
    assert by_name["lint-block-timestamp"].outcome == "accepted"
    assert "block-timestamp" in by_name["lint-block-timestamp"].checks
    assert by_name["lint-unchecked-block"].outcome == "accepted"
    assert by_name["lint-call-value-no-guard"].outcome == "accepted"
    assert "call-value-no-guard" in by_name["lint-call-value-no-guard"].checks


def test_guarded_call_value_has_no_finding():
    result = run_corpus(default_corpus())
    by_name = {c.name: c for c in result.per_case}
    assert "call-value-no-guard" not in by_name["lint-call-value-guarded"].checks
    assert by_name["lint-call-value-guarded"].outcome == "accepted"


def test_high_lint_findings_reject():
    result = run_corpus(default_corpus())
    by_name = {c.name: c for c in result.per_case}
    for name in ("lint-tx-origin", "lint-selfdestruct", "lint-delegatecall"):
        assert by_name[name].outcome == "rejected", name


def test_generation_failure_case():
    result = run_corpus(default_corpus())
    by_name = {c.name: c for c in result.per_case}
    assert by_name["generation-failed"].outcome == "rejected"
    assert "generation-failed" in by_name["generation-failed"].checks


def test_registry_covers_every_lint_rule():
    from skynet.web3.pattern_lint import RULE_CODES

    assert set(RULE_CODES) <= set(ALL_CHECKS)


def test_report_renders():
    text = report(run_corpus(default_corpus()))
    assert "Solidity generator coverage" in text
    assert "checks: 28/28 (100.0%)" in text
    assert "missed checks: none" in text
    assert "good-fenced: accepted" in text
    assert "empty-output: rejected" in text
    small = report(run_corpus([Case("good-fenced", SPEC, GOOD, "accept")]))
    assert "missed checks:" in small
    assert "empty-output" in small
