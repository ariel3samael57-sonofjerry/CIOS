"""Shared pattern linter for generated Solidity templates (stdlib only).

Regex-based checks over Solidity source, run by
lang/skynet/tests/test_web3_lint.py and used as the fallback by the
static-analysis helper (see web3/static_check.py). Each finding carries a
severity: high findings fail the lint test; medium and low are reported.

Comments and string literals are stripped (newlines preserved) before the
pattern rules run, so a pattern mentioned in a comment or a string is not
flagged. The SPDX, pragma and TODO rules run on the raw source instead,
because those markers live in comments.

Findings render in the shared CIOS diagnostic shape
`file:line:col: CODE: message` (see parity/DIAGNOSTICS.md) via
`Finding.format(filename)`; the linter tracks lines, not columns, so
the column is always 1.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, NamedTuple

SEVERITIES = ("high", "medium", "low")

# Shared-diagnostic code per rule id (parity/DIAGNOSTICS.md). Slither
# detector findings (rule "slither:<check>", produced by static_check)
# share SOL1400; unknown rules fall back to SOL1000.
RULE_CODES = {
    "tx-origin": "SOL1101",
    "selfdestruct": "SOL1102",
    "delegatecall": "SOL1103",
    "block-timestamp": "SOL1201",
    "unchecked-block": "SOL1202",
    "call-value-no-guard": "SOL1203",
    "missing-spdx": "SOL1301",
    "missing-pragma": "SOL1302",
    "todo-marker": "SOL1303",
}


def code_for_rule(rule: str) -> str:
    """Shared-diagnostic code for a rule id."""
    if rule in RULE_CODES:
        return RULE_CODES[rule]
    if rule.startswith("slither:"):
        return "SOL1400"
    return "SOL1000"


class Finding(NamedTuple):
    rule: str
    severity: str
    line: int
    message: str

    def format(self, filename: str) -> str:
        """Render in the shared shape: file:line:1: CODE: message."""
        return "%s:%d:1: %s: %s" % (
            filename, self.line, code_for_rule(self.rule), self.message)


# (rule id, severity, pattern, message) - matched against stripped source.
_PATTERN_RULES = [
    ("tx-origin", "high", re.compile(r"\btx\.origin\b"),
     "tx.origin used for authorization; use msg.sender"),
    ("selfdestruct", "high", re.compile(r"\b(selfdestruct|suicide)\b"),
     "selfdestruct/suicide destroys the contract"),
    ("delegatecall", "high", re.compile(r"\bdelegatecall\b"),
     "delegatecall runs foreign code in this contract's storage context; "
     "verify the target is trusted"),
    ("block-timestamp", "medium", re.compile(r"\bblock\.timestamp\b"),
     "block.timestamp is miner-adjustable; do not use it for randomness "
     "or critical deadlines"),
    ("unchecked-block", "medium", re.compile(r"\bunchecked\s*\{"),
     "unchecked arithmetic block; verify overflow is impossible"),
]

_CALL_VALUE_RE = re.compile(r"\.call\s*\{\s*value\s*:")
_TODO_RE = re.compile(r"\b(TODO|FIXME)\b")
_PRAGMA_RE = re.compile(r"^\s*pragma\s+solidity\b", re.M)


def _strip_comments_and_strings(source: str) -> str:
    """Replace comment and string contents with spaces (newlines kept)."""
    out = []
    i, n = 0, len(source)
    state = "code"
    while i < n:
        c = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        if state == "code":
            if c == "/" and nxt == "/":
                state = "line-comment"
                out.append("  ")
                i += 2
                continue
            if c == "/" and nxt == "*":
                state = "block-comment"
                out.append("  ")
                i += 2
                continue
            if c in ("'", '"'):
                state = "sq-string" if c == "'" else "dq-string"
                out.append(" ")
                i += 1
                continue
            out.append(c)
            i += 1
        elif state == "line-comment":
            if c == "\n":
                state = "code"
                out.append("\n")
            else:
                out.append(" ")
            i += 1
        elif state == "block-comment":
            if c == "*" and nxt == "/":
                state = "code"
                out.append("  ")
                i += 2
                continue
            out.append("\n" if c == "\n" else " ")
            i += 1
        else:  # sq-string or dq-string
            quote = "'" if state == "sq-string" else '"'
            if c == "\\" and i + 1 < n:
                out.append("  ")
                i += 2
                continue
            if c == quote:
                state = "code"
            out.append(" " if c != "\n" else "\n")
            i += 1
    return "".join(out)


def _line_of(clean: str, pos: int) -> int:
    return clean.count("\n", 0, pos) + 1


def lint_source(source: str) -> List[Finding]:
    """Lint one Solidity source string; returns findings sorted by line."""
    findings: List[Finding] = []
    clean = _strip_comments_and_strings(source)
    for rule, severity, pattern, message in _PATTERN_RULES:
        for match in pattern.finditer(clean):
            findings.append(Finding(rule, severity, _line_of(clean, match.start()), message))
    if "nonReentrant" not in clean:
        for match in _CALL_VALUE_RE.finditer(clean):
            findings.append(Finding(
                "call-value-no-guard", "medium", _line_of(clean, match.start()),
                "ether transfer via call{value:} without a nonReentrant guard; "
                "verify reentrancy is handled"))
    if "SPDX-License-Identifier" not in source:
        findings.append(Finding("missing-spdx", "low", 1, "no SPDX-License-Identifier comment"))
    if not _PRAGMA_RE.search(source):
        findings.append(Finding("missing-pragma", "medium", 1, "no pragma solidity directive"))
    for lineno, line in enumerate(source.splitlines(), 1):
        if _TODO_RE.search(line):
            findings.append(Finding("todo-marker", "low", lineno, "TODO/FIXME marker left in generated code"))
    findings.sort(key=lambda f: (f.line, f.rule))
    return findings


def lint_file(path) -> List[Finding]:
    """Lint one Solidity file."""
    return lint_source(Path(path).read_text(encoding="utf-8"))


def lint_paths(paths) -> Dict[str, List[Finding]]:
    """Lint several files; returns {path: findings}."""
    return {str(p): lint_file(p) for p in paths}


def high_severity(findings: List[Finding]) -> List[Finding]:
    """The high-severity subset of `findings`."""
    return [f for f in findings if f.severity == "high"]


def format_findings(findings: List[Finding], filename: str) -> List[str]:
    """Render findings in the shared shape, one line per finding."""
    return [f.format(filename) for f in findings]
