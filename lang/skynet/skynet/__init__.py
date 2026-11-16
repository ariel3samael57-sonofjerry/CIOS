"""Skynet v0.1 reference interpreter.

The language is specified in ``SPEC.md``. This package is a tree-walking
interpreter and the behavior oracle for v0.1. It depends only on the
Python standard library.
"""

from __future__ import annotations

__version__ = "0.1.0"

__all__ = ["__version__", "run_source"]


def run_source(source: str, *, filename: str = "<stdin>", stdout=None, source_path=None):
    """Execute ``source``. Returns ``(value, output)``.

    ``value`` is the value of the last statement, or unit when that statement
    is not an expression. ``output`` is everything written by ``print``.
    """
    from skynet.evaluator import run_source as _run_source

    return _run_source(source, filename=filename, stdout=stdout, source_path=source_path)
