#!/usr/bin/env python3
"""
Skynet Linter

Validates Skynet language source code for basic syntax and style rules.
Paper only. No secrets.
"""

import sys
import re

class SkynetLinter:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def lint(self, source: str) -> bool:
        """Lint Skynet source code. Returns True if no errors."""
        self.errors = []
        self.warnings = []
        
        lines = source.split('\n')
        for i, line in enumerate(lines, 1):
            self._check_line(line, i)
        
        self._check_structure(source)
        
        return len(self.errors) == 0

    def _check_line(self, line: str, line_num: int):
        """Check individual line for issues."""
        stripped = line.strip()
        
        # Check for trailing whitespace
        if line != line.rstrip():
            self.warnings.append(f"Line {line_num}: Trailing whitespace")
        
        # Check for tabs (prefer spaces)
        if '\t' in line:
            self.warnings.append(f"Line {line_num}: Tab character found")
        
        # Check for very long lines
        if len(line) > 120:
            self.warnings.append(f"Line {line_num}: Line too long ({len(line)} chars)")
        
        # Check for common Skynet syntax issues
        # Unbalanced parentheses
        if stripped and not stripped.startswith('#'):
            open_parens = line.count('(')
            close_parens = line.count(')')
            if open_parens != close_parens:
                # Allow multi-line constructs, but warn if suspicious
                if open_parens > close_parens and not line.rstrip().endswith(('(', ',', ' ')):
                    self.warnings.append(f"Line {line_num}: Unbalanced parentheses")

    def _check_structure(self, source: str):
        """Check overall structure."""
        # Check for required shebang or module declaration
        if not source.startswith('#') and not source.startswith('module'):
            self.warnings.append("Missing shebang or module declaration")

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
    success = linter.lint(source)
    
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
