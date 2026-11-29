"""Code coverage tool for the ai.gen Solidity generator (stdlib only).

Runs the generator (`skynet.web3.sol_emit_aigen`) over a corpus of cases
with canned generation functions and reports which review checks, lint
rules, extraction paths, and prompt features the corpus exercises — and
which it misses. The point is to keep the generator's review honest: a
check nobody's corpus trips is a check nobody would notice breaking.

A case is a contract spec plus a canned model reply (or an exception the
canned generator raises). Each case runs `generate()` and, independently,
`lint_source()` over the extracted source, so lint rules are recorded
even when structural review rejects the output first.

Registered checks (the full registry the default corpus must cover):

- validate (from `validate_output`): empty-output, missing-spdx,
  missing-pragma, no-contract, contract-name-mismatch,
  unbalanced-braces, unbalanced-parentheses, unbalanced-brackets,
  placeholder-marker.
- lint (from `pattern_lint.lint_source`): tx-origin, selfdestruct,
  delegatecall, block-timestamp, unchecked-block,
  call-value-no-guard, missing-spdx, missing-pragma, todo-marker.
- extract (from `extract_solidity`): fenced, preamble, passthrough.
- prompt (from `build_prompt`): description, state-vars, functions,
  string-params, tuple-params, default-name.
- generate: generation-failed (the canned generator raising).

Not in the registry: the `gen_fn is required` ValueError is a caller
contract, not a review check — it is covered by the generator's own
unit tests, not by a corpus.

Usage:

    from skynet.web3.coverage import default_corpus, run_corpus, report
    print(report(run_corpus(default_corpus())))

    python -m skynet.web3.coverage   # report for the default corpus
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, NamedTuple, Optional, Union

from skynet.web3.pattern_lint import lint_source
from skynet.web3.sol_emit_aigen import (
    GenerationError,
    build_prompt,
    extract_solidity,
    generate,
    validate_output,
)

# ---------------------------------------------------------------------------
# Registry: every check the tool knows about, grouped by where it lives.
# ---------------------------------------------------------------------------

VALIDATE_CHECKS = (
    "empty-output",
    "missing-spdx",
    "missing-pragma",
    "no-contract",
    "contract-name-mismatch",
    "unbalanced-braces",
    "unbalanced-parentheses",
    "unbalanced-brackets",
    "placeholder-marker",
)

LINT_RULES = (
    "tx-origin",
    "selfdestruct",
    "delegatecall",
    "block-timestamp",
    "unchecked-block",
    "call-value-no-guard",
    "missing-spdx",
    "missing-pragma",
    "todo-marker",
)

EXTRACT_PATHS = ("fenced", "preamble", "passthrough")

PROMPT_FEATURES = (
    "description",
    "state-vars",
    "functions",
    "string-params",
    "tuple-params",
    "default-name",
)

GENERATE_CHECKS = ("generation-failed",)

ALL_CHECKS = (
    VALIDATE_CHECKS + LINT_RULES + EXTRACT_PATHS + PROMPT_FEATURES + GENERATE_CHECKS
)

_FENCE_RE = re.compile(r"```(?:solidity|sol)?\s*\n(.*?)```", re.S)
_MARKERS = ("// SPDX-License-Identifier", "pragma solidity", "contract ")


def _validate_check_id(issue: str) -> Optional[str]:
    """Map a `validate_output` issue string to its registry id (None if new)."""
    if issue == "empty output":
        return "empty-output"
    if issue == "missing SPDX-License-Identifier":
        return "missing-spdx"
    if issue == "missing pragma solidity":
        return "missing-pragma"
    if issue == "no contract declaration found":
        return "no-contract"
    if issue.startswith("contract name is "):
        return "contract-name-mismatch"
    if issue.startswith("unbalanced braces"):
        return "unbalanced-braces"
    if issue.startswith("unbalanced parentheses"):
        return "unbalanced-parentheses"
    if issue.startswith("unbalanced brackets"):
        return "unbalanced-brackets"
    if issue.startswith("placeholder marker"):
        return "placeholder-marker"
    return None


def _extract_path(reply: str) -> str:
    """Which `extract_solidity` path a reply takes (by reply shape).

    Mirrors the extractor's own decision: a fence wins; otherwise the
    earliest marker decides — prose before it means "preamble", a marker
    at position 0 (or none at all) means "passthrough".
    """
    if _FENCE_RE.search(reply or ""):
        return "fenced"
    start = None
    for marker in _MARKERS:
        pos = (reply or "").find(marker)
        if pos != -1:
            start = pos if start is None else min(start, pos)
    if start is not None and start > 0:
        return "preamble"
    return "passthrough"


def _prompt_features(spec: Dict[str, Any]) -> List[str]:
    """Which `build_prompt` features a spec exercises."""
    features = []
    if spec.get("description"):
        features.append("description")
    if spec.get("state_vars"):
        features.append("state-vars")
    functions = spec.get("functions") or []
    if functions:
        features.append("functions")
        for func in functions:
            params = func.get("params")
            if isinstance(params, str) and params:
                features.append("string-params")
            if isinstance(params, (list, tuple)):
                for p in params:
                    if isinstance(p, (list, tuple)):
                        features.append("tuple-params")
            returns = func.get("returns")
            if isinstance(returns, str) and returns:
                features.append("string-params")
            if isinstance(returns, (list, tuple)):
                for r in returns:
                    if isinstance(r, (list, tuple)):
                        features.append("tuple-params")
    if not spec.get("name"):
        features.append("default-name")
    return sorted(set(features))


# ---------------------------------------------------------------------------
# Corpus
# ---------------------------------------------------------------------------

GOOD = """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract Counter {
    uint256 public count;
    function increment() public { count += 1; }
    function get() public view returns (uint256) { return count; }
}
"""

SPEC = {
    "name": "Counter",
    "description": "A simple counter.",
    "state_vars": [{"type": "uint256", "name": "count"}],
    "functions": [
        {"name": "increment", "params": [], "visibility": "public"},
        {"name": "get", "params": [], "returns": [("uint256", "value")], "visibility": "public"},
    ],
}


class Case(NamedTuple):
    """One corpus case: a spec plus a canned generator reply.

    `reply` is the model text returned by the canned generator, or an
    exception instance the canned generator raises. `expect` is
    "accept" or "reject" — what `generate()` should do with it.
    """

    name: str
    spec: Dict[str, Any]
    reply: Union[str, BaseException]
    expect: str


def default_corpus() -> List[Case]:
    """The built-in corpus: one case per registered check (at least)."""
    good_fenced = "Here it is:\n\n```solidity\n" + GOOD + "```"
    good_preamble = "Sure! Here is a complete implementation.\n\n" + GOOD
    cases = [
        Case("good-fenced", SPEC, good_fenced, "accept"),
        Case("good-preamble", SPEC, good_preamble, "accept"),
        Case("good-passthrough", SPEC, GOOD, "accept"),
        Case("empty-output", SPEC, "", "reject"),
        Case("missing-spdx", SPEC, GOOD.replace("// SPDX-License-Identifier: MIT\n", ""), "reject"),
        Case("missing-pragma", SPEC, GOOD.replace("pragma solidity ^0.8.0;\n", ""), "reject"),
        Case("no-contract", SPEC, "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.0;\n", "reject"),
        Case("name-mismatch", SPEC, GOOD.replace("Counter", "Other"), "reject"),
        Case("unbalanced-braces", SPEC, GOOD + "}\n", "reject"),
        Case("unbalanced-parens", SPEC, GOOD.replace("increment() public", "increment(( public"), "reject"),
        Case("unbalanced-brackets", SPEC, GOOD.replace("uint256 public count;", "uint256[ public count;"), "reject"),
        Case("placeholder-todo", SPEC, GOOD + "// TODO: finish\n", "reject"),
        Case("lint-tx-origin", SPEC, GOOD.replace("count += 1;", "require(tx.origin == msg.sender); count += 1;"), "reject"),
        Case("lint-selfdestruct", SPEC, GOOD.replace("count += 1;", "selfdestruct(payable(msg.sender)); count += 1;"), "reject"),
        Case("lint-delegatecall", SPEC, GOOD.replace("count += 1;", "(bool ok,) = address(0).delegatecall(\"\"); count += 1;"), "reject"),
        Case("lint-block-timestamp", SPEC, GOOD.replace("count += 1;", "count += block.timestamp;"), "accept"),
        Case("lint-unchecked-block", SPEC, GOOD.replace("count += 1;", "unchecked { count += 1; }"), "accept"),
        Case("lint-call-value-no-guard", SPEC, GOOD.replace("count += 1;", "(bool ok,) = payable(msg.sender).call{value: 1}(\"\"); require(ok); count += 1;"), "accept"),
        Case("lint-call-value-guarded", SPEC, GOOD.replace("count += 1;", "nonReentrant(); (bool ok,) = payable(msg.sender).call{value: 1}(\"\"); require(ok); count += 1;"), "accept"),
        Case("prompt-minimal", {"name": "Empty"}, "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.0;\n\ncontract Empty {}\n", "accept"),
        Case("prompt-string-params", {"name": "C", "functions": [{"name": "f", "params": "uint256 x", "visibility": "public"}]}, "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.0;\n\ncontract C {\n    function f(uint256 x) public {}\n}\n", "accept"),
        Case("prompt-default-name", {}, "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.0;\n\ncontract Contract {}\n", "accept"),
        Case("generation-failed", SPEC, RuntimeError("model timed out"), "reject"),
    ]
    return cases


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------


class CaseResult(NamedTuple):
    name: str
    outcome: str  # "accepted" | "rejected"
    expected: str
    matched: bool
    checks: List[str]
    unknown_issues: List[str]


class CoverageResult(NamedTuple):
    total_cases: int
    accepted: int
    rejected: int
    mismatched: List[str]
    checks_hit: Dict[str, int]
    checks_missed: List[str]
    unknown_issues: List[str]
    coverage_pct: float
    per_case: List[CaseResult]

    @property
    def checks_total(self) -> int:
        return len(ALL_CHECKS)


def _canned_fn(reply: Union[str, BaseException]):
    def gen(prompt: str) -> str:
        if isinstance(reply, BaseException):
            raise reply
        return reply

    return gen


def run_corpus(cases: List[Case]) -> CoverageResult:
    """Run the generator over a corpus; report which checks were hit."""
    hits: Dict[str, int] = {check: 0 for check in ALL_CHECKS}
    unknown: List[str] = []
    per_case: List[CaseResult] = []
    accepted = 0
    mismatched: List[str] = []
    for case in cases:
        checks: List[str] = []
        case_unknown: List[str] = []
        if isinstance(case.reply, BaseException):
            checks.append("generation-failed")
        else:
            checks.append(_extract_path(case.reply))
            checks.extend(_prompt_features(case.spec))
            source = extract_solidity(case.reply)
            for issue in validate_output(source, case.spec):
                check_id = _validate_check_id(issue)
                if check_id is None:
                    case_unknown.append(issue)
                else:
                    checks.append(check_id)
            for finding in lint_source(source):
                checks.append(finding.rule)
        try:
            generate(case.spec, _canned_fn(case.reply))
            outcome = "accepted"
        except GenerationError:
            outcome = "rejected"
        for check in sorted(set(checks)):
            if check in hits:
                hits[check] += 1
            else:
                case_unknown.append("unregistered check: %s" % check)
        unknown.extend(case_unknown)
        if outcome == "accepted":
            accepted += 1
        expected = "accepted" if case.expect == "accept" else "rejected"
        matched = outcome == expected
        if not matched:
            mismatched.append(case.name)
        per_case.append(
            CaseResult(
                name=case.name,
                outcome=outcome,
                expected=expected,
                matched=matched,
                checks=sorted(set(checks)),
                unknown_issues=case_unknown,
            )
        )
    missed = [check for check in ALL_CHECKS if hits[check] == 0]
    coverage = 100.0 * (len(ALL_CHECKS) - len(missed)) / len(ALL_CHECKS)
    return CoverageResult(
        total_cases=len(cases),
        accepted=accepted,
        rejected=len(cases) - accepted,
        mismatched=mismatched,
        checks_hit={k: v for k, v in hits.items() if v > 0},
        checks_missed=missed,
        unknown_issues=sorted(set(unknown)),
        coverage_pct=coverage,
        per_case=per_case,
    )


def report(result: CoverageResult) -> str:
    """Render a human-readable coverage report."""
    lines = [
        "Solidity generator coverage",
        "cases: %d (accepted %d, rejected %d)"
        % (result.total_cases, result.accepted, result.rejected),
        "checks: %d/%d (%.1f%%)"
        % (result.checks_total - len(result.checks_missed), result.checks_total, result.coverage_pct),
    ]
    if result.mismatched:
        lines.append("mismatched expectations: %s" % ", ".join(result.mismatched))
    if result.checks_missed:
        lines.append("missed checks: %s" % ", ".join(result.checks_missed))
    else:
        lines.append("missed checks: none")
    if result.unknown_issues:
        lines.append("unknown issues: %s" % "; ".join(result.unknown_issues))
    lines.append("per case:")
    for case in result.per_case:
        mark = "" if case.matched else "  <-- expected %s" % case.expected
        lines.append(
            "  %s: %s [%s]%s"
            % (case.name, case.outcome, ", ".join(case.checks), mark)
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(report(run_corpus(default_corpus())))
