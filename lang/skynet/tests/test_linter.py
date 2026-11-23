"""Tests for the standalone Skynet linter (lang/skynet/linter.py).

The linter's diagnostics use the shared CIOS shape
`file:line:col: CODE: message` (see parity/DIAGNOSTICS.md).
"""

from linter import LINT_CODES, SkynetLinter


def test_clean_source_has_no_warnings():
    linter = SkynetLinter()
    assert linter.lint("# Skynet module\nmodule test\nfunc main() {\n    return 0\n}\n")
    assert linter.warnings == []


def test_trailing_whitespace_uses_shared_shape():
    linter = SkynetLinter()
    linter.lint("func main() { \nreturn 0\n}\n", "t.sky")
    assert "t.sky:1:14: SKY2001: Trailing whitespace" in linter.warnings


def test_tab_and_long_line_use_shared_shape():
    linter = SkynetLinter()
    linter.lint("# m\n\tlet x = 1\n" + "x" * 121 + "\n", "t.sky")
    assert "t.sky:2:1: SKY2002: Tab character found" in linter.warnings
    assert "t.sky:3:121: SKY2003: Line too long (121 chars)" in linter.warnings


def test_missing_shebang_uses_positionless_shape():
    linter = SkynetLinter()
    linter.lint("func main() {\n}\n", "t.sky")
    assert "t.sky: SKY2005: Missing shebang or module declaration" in linter.warnings


def test_lint_codes_cover_all_rules():
    assert LINT_CODES == {
        "trailing-whitespace": "SKY2001",
        "tab-character": "SKY2002",
        "line-too-long": "SKY2003",
        "unbalanced-parens": "SKY2004",
        "missing-shebang": "SKY2005",
    }
