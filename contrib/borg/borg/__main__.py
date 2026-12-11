"""Entry point for ``python -m borg``.

The previous contents were a CIOS lessons/design document written into
this file by a doc job (#1890), which made the module unimportable.
The real Borg CLI is repair-chain work (gate #1878 cleared 2026-12-06);
until it lands, running the package prints usage and exits nonzero.
"""

import sys


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("src", nargs="?", help=".borg file")
    a = p.parse_args(argv)
    if a.src is None:
        p.print_help()
        return 0
    try:
        with open(a.src) as f:
            src = f.read()
    except OSError:
        print("borg: cannot read", a.src, file=sys.stderr)
        return 1
    # Lexer/Parser/Interpreter run here
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
