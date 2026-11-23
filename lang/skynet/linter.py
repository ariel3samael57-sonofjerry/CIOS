#!/usr/bin/env python3
"""
Skynet Linter

Validates Skynet language source code for basic syntax and style rules.
Paper only. No secrets.

Diagnostics use the shared CIOS shape `file:line:col: CODE: message`
(see parity/DIAGNOSTICS.md); warnings and errors are stored as
rendered diagnostic lines.
"""

import sys
import re
from typing import Optional

# Shared-diagnostic codes for the linter rules (parity/DIAGNOSTICS.md).
LINT_CODES = {
    "trailing-whitespace": "SKY2001",
    "tab-character": "SKY2002",
    "line-too-long": "SKY2003",
    "unbalanced-parens": "SKY2004",
    "missing-shebang": "SKY2005",
}


class SkynetLinter:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def lint(self, source: str, filename: str = "<input>") -> bool:
        """Lint Skynet source code. Returns True if no errors."""
        self.errors = []
        self.warnings = []
        self._filename = filename

        lines = source.split('\n')
        for i, line in enumerate(lines, 1):
            self._check_line(line, i)

        self._check_structure(source)

        return len(self.errors) == 0

    def _diag(self, rule: str, line: Optional[int], col: Optional[int],
              message: str) -> str:
        """Render one diagnostic in the shared shape."""
        code = LINT_CODES[rule]
        if line is None:
            return f"{self._filename}: {code}: {message}"
        return f"{self._filename}:{line}:{col}: {code}: {message}"

    def _check_line(self, line: str, line_num: int):
        """Check individual line for issues."""
        stripped = line.strip()

        # Check for trailing whitespace
        if line != line.rstrip():
            col = len(line.rstrip()) + 1
            self.warnings.append(self._diag(
                "trailing-whitespace", line_num, col, "Trailing whitespace"))

        # Check for tabs (prefer spaces)
        if '\t' in line:
            col = line.index('\t') + 1
            self.warnings.append(self._diag(
                "tab-character", line_num, col, "Tab character found"))

        # Check for very long lines
        if len(line) > 120:
            self.warnings.append(self._diag(
                "line-too-long", line_num, 121,
                f"Line too long ({len(line)} chars)"))

        # Check for common Skynet syntax issues
        # Unbalanced parentheses
        if stripped and not stripped.startswith('#'):
            open_parens = line.count('(')
            close_parens = line.count(')')
            if open_parens != close_parens:
                # Allow multi-line constructs, but warn if suspicious
                if open_parens > close_parens and not line.rstrip().endswith(('(', ',', ' ')):
                    self.warnings.append(self._diag(
                        "unbalanced-parens", line_num, 1,
                        "Unbalanced parentheses"))

    def _check_structure(self, source: str):
        """Check overall structure."""
        # Check for required shebang or module declaration
        if not source.startswith('#') and not source.startswith('module'):
            self.warnings.append(self._diag(
                "missing-shebang", None, None,
                "Missing shebang or module declaration"))

    def get_report(self) -> str:
        """Generate lint report."""
        lines = []
        if self.errors:
            lines.append("ERRORS:")
            for err in self.errors:
                lines.append(f"  - {err}")
        
        if self.warnings:
            lines.append("WARNINGS:")
            for warn in self.warnings:
                lines.append(f"  - {warn}")
        
        if not self.errors and not self.warnings:
            lines.append("No issues found.")
        
        return '\n'.join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: skynet_linter <file.skynet>", file=sys.stderr)
        return 1
    
    filepath = sys.argv[1]
    try:
        with open(filepath, 'r') as f:
            source = f.read()
    except FileNotFoundError:
        print(f"Error: File not found: {filepath}", file=sys.stderr)
        return 1
    except IOError as e:
        print(f"Error: Could not read file: {e}", file=sys.stderr)
        return 1
    
    linter = SkynetLinter()
    success = linter.lint(source, filepath)
    
    print(linter.get_report())
    
    if not success:
        print("\nLint failed with errors.", file=sys.stderr)
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())


# Tests
if __name__ == '__test__':
    def test_valid_source():
        linter = SkynetLinter()
        source = """# Skynet module
module test
func main() {
    return 0
}
"""
        assert linter.lint(source)

    def test_unbalanced_braces():
        linter = SkynetLinter()
        source = "func main() {\nreturn 0\n"
        assert not linter.lint(source)

    def test_trailing_whitespace():
        linter = SkynetLinter()
        source = "func main() { \nreturn 0\n}\n"
        linter.lint(source)
        assert any("Trailing whitespace" in w for w in linter.warnings)

    test_valid_source()
    test_unbalanced_braces()
    test_trailing_whitespace()
    print("All tests passed.")
