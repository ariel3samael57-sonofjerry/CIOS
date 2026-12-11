"""Entry point for ``python -m borg``: run a .borg source file.

Usage: python -m borg <file.borg>
Exit codes: 0 success (including --help), 1 unreadable file or
lex/parse/runtime error (message on stderr).
"""

import argparse
import sys


def main(argv=None):
    p = argparse.ArgumentParser(prog="borg", description="Run a Borg source file.")
    p.add_argument("src", nargs="?", help=".borg file to execute")
    a = p.parse_args(argv)
    if a.src is None:
        p.print_help()
        return 0
    try:
        with open(a.src) as f:
            src = f.read()
    except OSError as e:
        print("borg: cannot read %s: %s" % (a.src, e.strerror or e), file=sys.stderr)
        return 1
    from borg.lexer import Lexer
    from borg.parser import Parser
    from borg.interpreter import Interpreter, BorgRuntimeError
    try:
        program = Parser(Lexer(src)).parse()
        Interpreter().run(program)
    except (SyntaxError, BorgRuntimeError) as e:
        print("borg: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
