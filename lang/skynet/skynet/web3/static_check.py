"""Static analysis for generated Solidity contracts (stdlib only).

Runs Slither when it is installed, and falls back to the shared pattern
linter (see web3/pattern_lint.py) otherwise. Slither is not installed on
the CIOS host or in CI, so the fallback is the path that runs today; the
Slither path is exercised by mocked tests.

Findings use the pattern linter's Finding shape (rule, severity, line,
message) so callers treat both tools the same way. A file Slither cannot
analyze (for example when solc is missing) falls back to the pattern
linter individually, so one bad file never blocks the rest.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from skynet.web3.pattern_lint import Finding, lint_file

_IMPACT_TO_SEVERITY = {
    "High": "high",
    "Medium": "medium",
    "Low": "low",
    "Informational": "low",
    "Optimization": "low",
}


def slither_bin() -> Optional[str]:
    """Path to the slither binary, or None when Slither is not installed."""
    return shutil.which("slither")


def _slither_findings(payload: dict) -> List[Finding]:
    """Map a Slither --json report onto Finding objects."""
    findings = []
    detectors = (payload.get("results") or {}).get("detectors") or []
    for det in detectors:
        check = det.get("check", "unknown")
        severity = _IMPACT_TO_SEVERITY.get(det.get("impact", ""), "low")
        line = 1
        elements = det.get("elements") or []
        if elements:
            mapping = elements[0].get("source_mapping") or {}
            lines = mapping.get("lines") or []
            if lines:
                line = lines[0]
        description = (det.get("description") or check).strip()
        message = description.splitlines()[0] if description else check
        findings.append(Finding("slither:" + check, severity, line, message))
    return findings


def _run_slither(binary: str, path: Path) -> List[Finding]:
    """Run Slither on one file; raises ValueError when it cannot analyze it."""
    proc = subprocess.run(
        [binary, str(path), "--json", "-"],
        capture_output=True, text=True, timeout=300)
    if proc.returncode != 0:
        raise ValueError("slither exited %d: %s"
                         % (proc.returncode, (proc.stderr or "").strip()[-200:]))
    try:
        payload = json.loads(proc.stdout or "{}")
    except ValueError:
        raise ValueError("slither returned invalid JSON")
    if not payload.get("success", True):
        raise ValueError("slither reported failure")
    return _slither_findings(payload)


def analyze(paths, use_slither: bool = True) -> Tuple[str, Dict[str, List[Finding]]]:
    """Analyze files with Slither when available, else the pattern linter.

    Returns (tool, {path: findings}) where tool is "slither",
    "pattern-linter", or "slither+pattern-linter" when some files fell
    back because Slither could not analyze them.
    """
    binary = slither_bin() if use_slither else None
    fell_back = False
    results: Dict[str, List[Finding]] = {}
    for path in paths:
        path = Path(path)
        if binary:
            try:
                results[str(path)] = _run_slither(binary, path)
                continue
            except (ValueError, OSError, subprocess.TimeoutExpired):
                fell_back = True
        results[str(path)] = lint_file(path)
    if not binary:
        tool = "pattern-linter"
    elif fell_back:
        tool = "slither+pattern-linter"
    else:
        tool = "slither"
    return tool, results
