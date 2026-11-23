"""Tests for the shared Solidity pattern linter (skynet.web3.pattern_lint)."""

from pathlib import Path

from skynet.web3.pattern_lint import (
    Finding,
    code_for_rule,
    format_findings,
    lint_file,
    lint_source,
)

SKYNET_ROOT = Path(__file__).resolve().parents[1]  # lang/skynet
REPO_ROOT = Path(__file__).resolve().parents[3]  # repo root
TEMPLATE_DIRS = [
    SKYNET_ROOT / "web3" / "templates",
    REPO_ROOT / "contrib" / "ai-lang" / "templates",
]

CLEAN = """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract Clean {
    uint256 public value;
    function set(uint256 v) public { value = v; }
}
"""


def rules(findings):
    return {f.rule for f in findings}


def test_clean_contract_has_no_findings():
    assert lint_source(CLEAN) == []


def test_tx_origin_is_high():
    src = CLEAN + "\nfunction auth() public {\n    require(tx.origin == owner);\n}\n"
    found = lint_source(src)
    assert "tx-origin" in rules(found)
    assert [f for f in found if f.rule == "tx-origin"][0].severity == "high"


def test_selfdestruct_and_delegatecall_are_high():
    src = CLEAN + "\nfunction kill() public { selfdestruct(payable(owner)); }\n"
    assert "selfdestruct" in rules(lint_source(src))
    src = CLEAN + "\nfunction fwd(bytes memory d) public { (bool ok, ) = impl.delegatecall(d); }\n"
    assert "delegatecall" in rules(lint_source(src))


def test_call_value_without_guard_is_medium():
    src = CLEAN + "\nfunction pay(address to, uint256 a) public {\n    (bool ok, ) = to.call{value: a}(\"\");\n}\n"
    found = lint_source(src)
    assert "call-value-no-guard" in rules(found)
    assert [f for f in found if f.rule == "call-value-no-guard"][0].severity == "medium"


def test_call_value_with_guard_is_quiet():
    src = CLEAN + "\nfunction pay(address to, uint256 a) public nonReentrant {\n    (bool ok, ) = to.call{value: a}(\"\");\n}\n"
    assert "call-value-no-guard" not in rules(lint_source(src))


def test_block_timestamp_and_unchecked_are_medium():
    src = CLEAN + "\nfunction v() public view returns (uint256) { return block.timestamp; }\n"
    assert "block-timestamp" in rules(lint_source(src))
    src = CLEAN + "\nfunction inc(uint256 x) public pure returns (uint256) { unchecked { return x + 1; } }\n"
    assert "unchecked-block" in rules(lint_source(src))


def test_missing_spdx_and_pragma():
    assert "missing-spdx" in rules(lint_source("pragma solidity ^0.8.0;\ncontract C {}"))
    assert "missing-pragma" in rules(lint_source("// SPDX-License-Identifier: MIT\ncontract C {}"))


def test_todo_marker_is_low():
    src = CLEAN + "\n// TODO: add access control\n"
    found = lint_source(src)
    assert "todo-marker" in rules(found)
    assert [f for f in found if f.rule == "todo-marker"][0].severity == "low"


def test_patterns_in_comments_and_strings_are_ignored():
    src = """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;
// Note: never use tx.origin or selfdestruct here.
contract C {
    string public note = "tx.origin is bad";
}
"""
    assert lint_source(src) == []


def test_finding_lines_are_accurate():
    src = CLEAN + "\n\nfunction auth() public {\n    require(tx.origin == owner);\n}\n"
    found = [f for f in lint_source(src) if f.rule == "tx-origin"]
    assert len(found) == 1
    assert found[0].line == 11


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
    highs = []
    for path in _template_files():
        for finding in lint_file(path):
            if finding.severity == "high":
                highs.append(f"{path}:{finding.line} [{finding.rule}] {finding.message}")
    assert not highs, "high-severity linter hits:\n" + "\n".join(highs)


def test_linter_finds_known_medium_patterns_in_templates():
    """Pin the linter to real template content (guards against silent no-ops)."""
    vesting = SKYNET_ROOT / "web3" / "templates" / "vesting"
    assert "block-timestamp" in rules(lint_file(vesting))
    escrow = SKYNET_ROOT / "web3" / "templates" / "escrow"
    assert "call-value-no-guard" in rules(lint_file(escrow))


def test_finding_format_uses_shared_diagnostic_shape():
    finding = Finding("tx-origin", "high", 11,
                      "tx.origin used for authorization; use msg.sender")
    assert finding.format("c.sol") == (
        "c.sol:11:1: SOL1101: "
        "tx.origin used for authorization; use msg.sender"
    )


def test_code_for_rule_covers_all_rules():
    expected = {
        "tx-origin": "SOL1101",
        "selfdestruct": "SOL1102",
        "delegatecall": "SOL1103",
        "block-timestamp": "SOL1201",
        "unchecked-block": "SOL1202",
        "call-value-no-guard": "SOL1203",
        "missing-spdx": "SOL1301",
        "missing-pragma": "SOL1302",
        "todo-marker": "SOL1303",
        "slither:reentrancy-eth": "SOL1400",
        "no-such-rule": "SOL1000",
    }
    for rule, code in expected.items():
        assert code_for_rule(rule) == code


def test_format_findings_renders_each_finding():
    findings = lint_source("contract C {}\n")
    lines = format_findings(findings, "c.sol")
    assert lines == [f.format("c.sol") for f in findings]
    assert any(line.startswith("c.sol:1:1: SOL1301: ") for line in lines)
    assert any(line.startswith("c.sol:1:1: SOL1302: ") for line in lines)
