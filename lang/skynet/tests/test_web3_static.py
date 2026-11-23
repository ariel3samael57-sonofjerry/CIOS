"""Tests for Slither-or-pattern-linter analysis (skynet.web3.static_check)."""

import json
from pathlib import Path
from unittest import mock

from skynet.web3 import static_check

SKYNET_ROOT = Path(__file__).resolve().parents[1]  # lang/skynet
REPO_ROOT = Path(__file__).resolve().parents[3]  # repo root
TEMPLATE_DIRS = [
    SKYNET_ROOT / "web3" / "templates",
    REPO_ROOT / "contrib" / "ai-lang" / "templates",
]

SLITHER_JSON = {
    "success": True,
    "results": {
        "detectors": [
            {"check": "reentrancy-eth", "impact": "High",
             "description": "Reentrancy in Contract.withdraw.\nMore detail here.",
             "elements": [{"source_mapping": {"lines": [42]}}]},
            {"check": "low-level-calls", "impact": "Low",
             "description": "Low level call in Contract.f.",
             "elements": [{"source_mapping": {"lines": [7]}}]},
        ]
    },
}


def test_slither_findings_are_mapped():
    found = static_check._slither_findings(SLITHER_JSON)
    by_rule = {f.rule: f for f in found}
    assert by_rule["slither:reentrancy-eth"].severity == "high"
    assert by_rule["slither:reentrancy-eth"].line == 42
    assert by_rule["slither:reentrancy-eth"].message == "Reentrancy in Contract.withdraw."
    assert by_rule["slither:low-level-calls"].severity == "low"
    assert by_rule["slither:low-level-calls"].line == 7


def test_slither_unknown_impact_defaults_to_low():
    payload = {"success": True, "results": {"detectors": [
        {"check": "weird", "impact": "Cosmic", "description": "x", "elements": []}]}}
    found = static_check._slither_findings(payload)
    assert found[0].severity == "low"
    assert found[0].line == 1


def _fake_run_ok(*args, **kwargs):
    class Proc:
        returncode = 0
        stdout = json.dumps(SLITHER_JSON)
        stderr = ""

    return Proc()


def test_analyze_uses_slither_when_installed(tmp_path):
    target = tmp_path / "c.sol"
    target.write_text("contract C {}")
    with mock.patch("skynet.web3.static_check.shutil.which", return_value="/usr/bin/slither"):
        with mock.patch("skynet.web3.static_check.subprocess.run", side_effect=_fake_run_ok) as run:
            tool, results = static_check.analyze([target])
    assert tool == "slither"
    assert [f.rule for f in results[str(target)]] == ["slither:reentrancy-eth", "slither:low-level-calls"]
    assert run.call_args[0][0][:2] == ["/usr/bin/slither", str(target)]


def test_analyze_falls_back_when_slither_missing(tmp_path):
    target = tmp_path / "c.sol"
    target.write_text("// SPDX-License-Identifier: MIT\npragma solidity ^0.8.0;\n"
                      "contract C { function f() public { require(tx.origin == msg.sender); } }")
    with mock.patch("skynet.web3.static_check.shutil.which", return_value=None):
        tool, results = static_check.analyze([target])
    assert tool == "pattern-linter"
    assert [f.rule for f in results[str(target)]] == ["tx-origin"]


def test_analyze_falls_back_when_slither_fails(tmp_path):
    target = tmp_path / "c.sol"
    target.write_text("// SPDX-License-Identifier: MIT\npragma solidity ^0.8.0;\ncontract C {}")

    def _boom(*args, **kwargs):
        raise OSError("no solc")

    with mock.patch("skynet.web3.static_check.shutil.which", return_value="/usr/bin/slither"):
        with mock.patch("skynet.web3.static_check.subprocess.run", side_effect=_boom):
            tool, results = static_check.analyze([target])
    assert tool == "slither+pattern-linter"
    assert results[str(target)] == []


def _template_files():
    files = []
    for template_dir in TEMPLATE_DIRS:
        if not template_dir.is_dir():
            # The AI-lang templates live outside lang/skynet: present in a
            # repo checkout, absent in the standalone live tree.
            continue
        found = sorted(p for p in template_dir.iterdir() if p.is_file())
        assert found, f"no templates found in {template_dir}"
        files.extend(found)
    assert files, "no templates found in any template dir"
    return files


def test_no_high_severity_in_generated_templates():
    tool, results = static_check.analyze(_template_files())
    highs = []
    for path, findings in results.items():
        for finding in findings:
            if finding.severity == "high":
                highs.append(f"{path}:{finding.line} [{finding.rule}] {finding.message}")
    assert not highs, f"high-severity static-analysis hits (tool={tool}):\n" + "\n".join(highs)
