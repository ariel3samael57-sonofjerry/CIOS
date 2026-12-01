"""`python -m skynet [file.sky | fmt ...]`."""

from __future__ import annotations

import sys
from pathlib import Path

from skynet.errors import SkynetError
from skynet.evaluator import run_file
from skynet.formatter import main as fmt_main
from skynet.repl import repl

HELP = """\
usage: python -m skynet [file.sky]
       python -m skynet fmt [--check] [-w|--write] <file.sky>...

Run a Skynet program. With no file, start a REPL.
Statements end with ';'. The REPL keeps reading while a statement is unfinished.

Subcommands:
  fmt       format .sky files canonically (stdout by default;
            --check reports files that need formatting,
            -w/--write rewrites them in place)

Options:
  -h, --help    show this help and exit
"""


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        args = sys.argv[1:]
    else:
        args = list(argv)
    if not args:
        return repl()
    if args in (["-h"], ["--help"]):
        sys.stdout.write(HELP)
        return 0
    if args[0] == "fmt":
        return fmt_main(args[1:])
    if len(args) != 1 or args[0].startswith("-"):
        sys.stderr.write("usage: python -m skynet [file.sky]\n")
        return 2
    path = Path(args[0])
    if not path.is_file():
        sys.stderr.write(f"error: file not found: {args[0]}\n")
        return 2
    try:
        run_file(path)
    except SkynetError as err:
        sys.stderr.write(err.format() + "\n")
        return 1
    return 0
