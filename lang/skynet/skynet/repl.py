"""Read-eval-print loop. A chunk that is still open waits for another line."""

from __future__ import annotations

import sys

from skynet.errors import Incomplete, SkynetError
from skynet.evaluator import Interpreter, World
from skynet.values import Unit, debug


def repl(stdin=None, stdout=None, stderr=None) -> int:
    """Run the REPL. Returns a process exit code."""
    if stdin is None:
        stdin = sys.stdin
    if stdout is None:
        stdout = sys.stdout
    if stderr is None:
        stderr = sys.stderr
    world = World(stdout)
    interpreter = Interpreter(world, "<stdin>", None)
    buffer: list[str] = []
    interactive = _isatty(stdin) and _isatty(stdout)
    while True:
        if interactive:
            stdout.write(">> " if not buffer else ".. ")
            stdout.flush()
        try:
            line = stdin.readline()
        except KeyboardInterrupt:
            stdout.write("\n")
            buffer.clear()
            continue
        if line == "":
            if not buffer:
                return 0
            source = "".join(buffer)
            buffer.clear()
            try:
                value = interpreter.run(source)
            except SkynetError as err:
                _report(err, stderr)
                return 1
            _show(value, stdout)
            return 0
        buffer.append(line if line.endswith("\n") else line + "\n")
        source = "".join(buffer)
        try:
            value = interpreter.run(source)
        except Incomplete:
            continue
        except KeyboardInterrupt:
            stderr.write("\n")
            buffer.clear()
            continue
        except SkynetError as err:
            _report(err, stderr)
            buffer.clear()
            continue
        buffer.clear()
        _show(value, stdout)


def _show(value: object, stdout) -> None:
    if type(value) is not Unit:
        stdout.write(debug(value) + "\n")


def _report(err: SkynetError, stderr) -> None:
    if err.filename is None:
        err.filename = "<stdin>"
    stderr.write(err.format() + "\n")


def _isatty(stream) -> bool:
    try:
        return bool(stream.isatty())
    except Exception:
        return False
