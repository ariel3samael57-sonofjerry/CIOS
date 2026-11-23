"""Tests for the ai.gen Solidity generator core (skynet.web3.sol_emit_aigen)."""

import pytest

from skynet.web3.sol_emit_aigen import (
    GenerationError,
    build_prompt,
    extract_solidity,
    generate,
    validate_output,
)

SPEC = {
    "name": "Counter",
    "description": "A simple counter.",
    "state_vars": [{"type": "uint256", "name": "count"}],
    "functions": [
        {"name": "increment", "params": [], "visibility": "public"},
        {"name": "get", "params": [], "returns": [("uint256", "value")], "visibility": "public"},
    ],
}

GOOD = """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract Counter {
    uint256 public count;
    function increment() public { count += 1; }
    function get() public view returns (uint256) { return count; }
}
"""


def test_build_prompt_covers_spec():
    prompt = build_prompt(SPEC)
    assert "Counter" in prompt
    assert "A simple counter." in prompt
    assert "uint256 count" in prompt
    assert "increment()" in prompt
    assert "get() returns (uint256 value)" in prompt
    assert "SPDX-License-Identifier" in prompt
    assert "never tx.origin" in prompt


def test_build_prompt_accepts_string_params():
    prompt = build_prompt({"name": "C", "functions": [{"name": "f", "params": "uint256 x"}]})
    assert "f(uint256 x)" in prompt


def test_extract_solidity_fenced():
    reply = "Here is the contract:\n\n```solidity\n" + GOOD + "```\n\nHope this helps."
    assert extract_solidity(reply) == GOOD
    reply = "```\n" + GOOD + "```"
    assert extract_solidity(reply) == GOOD


def test_extract_solidity_strips_preamble():
    reply = "Sure! Here is a complete implementation.\n\n" + GOOD
    assert extract_solidity(reply) == GOOD


def test_extract_solidity_passthrough():
    assert extract_solidity(GOOD) == GOOD
    assert extract_solidity("  contract C {}  ") == "contract C {}\n"


def test_validate_good_output():
    assert validate_output(GOOD, SPEC) == []


def test_validate_reports_problems():
    assert "missing SPDX-License-Identifier" in validate_output(GOOD.replace("// SPDX-License-Identifier: MIT\n", ""), SPEC)
    assert "missing pragma solidity" in validate_output(GOOD.replace("pragma solidity ^0.8.0;\n", ""), SPEC)
    assert any("expected Counter" in i for i in validate_output(GOOD.replace("Counter", "Other"), SPEC))
    assert any("unbalanced braces" in i for i in validate_output(GOOD + "}", SPEC))
    assert any("placeholder marker" in i for i in validate_output(GOOD + "// TODO: finish\n", SPEC))
    assert validate_output("", SPEC) == ["empty output"]
    assert "no contract declaration found" in validate_output(
        "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.0;\n", SPEC)


def test_generate_accepts_good_output():
    def fake_gen(prompt):
        assert "Counter" in prompt
        return "Here it is:\n\n```solidity\n" + GOOD + "```"

    result = generate(SPEC, fake_gen)
    assert result.source == GOOD
    assert result.prompt == build_prompt(SPEC)
    assert result.lint == []


def test_generate_rejects_bad_structure():
    def fake_gen(prompt):
        return GOOD.replace("pragma solidity ^0.8.0;\n", "")

    with pytest.raises(GenerationError) as excinfo:
        generate(SPEC, fake_gen)
    assert "missing pragma solidity" in excinfo.value.issues


def test_generate_rejects_high_lint_finding():
    bad = GOOD.replace("count += 1;", "require(tx.origin == msg.sender); count += 1;")

    def fake_gen(prompt):
        return bad

    with pytest.raises(GenerationError) as excinfo:
        generate(SPEC, fake_gen)
    assert any("tx-origin" in i for i in excinfo.value.issues)


def test_generate_wraps_generator_failure():
    def boom(prompt):
        raise RuntimeError("model timed out")

    with pytest.raises(GenerationError, match="generation failed"):
        generate(SPEC, boom)


def test_generate_requires_gen_fn():
    with pytest.raises(ValueError, match="gen_fn is required"):
        generate(SPEC, None)
