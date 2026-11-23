"""User-facing Skynet errors and non-local control signals."""

from __future__ import annotations


class SkynetError(Exception):
    """A language error that should be shown with a source location."""

    def __init__(
        self,
        message: str,
        line: int | None = None,
        column: int | None = None,
        filename: str | None = None,
        *,
        code: str | None = None,
    ) -> None:
        self.message = message
        self.line = line
        self.column = column
        self.filename = filename
        # Shared-diagnostic code (see parity/DIAGNOSTICS.md), when the
        # raiser knows one. The checker reports SKY1000 when unset.
        self.code = code
        super().__init__(self.format())

    def attach(
        self,
        line: int | None,
        column: int | None,
        filename: str | None,
    ) -> SkynetError:
        """Fill in a location when the raiser did not have one."""
        if self.line is None and line is not None:
            self.line = line
            self.column = column
        if self.filename is None and filename is not None:
            self.filename = filename
        return self

    def format(self) -> str:
        if self.line is None:
            if self.filename:
                return f"error: {self.message} at {self.filename}"
            return f"error: {self.message}"
        column = self.column if self.column is not None else 1
        loc = f"{self.line}:{column}"
        if self.filename:
            loc = f"{self.filename}:{loc}"
        return f"error: {self.message} at {loc}"


class Incomplete(SkynetError):
    """The source ended before a token or statement was finished.

    The REPL reads another line. A file reports the same text as an error.
    """


class ReturnSignal(Exception):
    """Internal: a `return` or a failing `?` leaving the current function."""

    def __init__(self, value: object) -> None:
        self.value = value


class BreakSignal(Exception):
    """Internal: `break` leaving the innermost loop."""


class ContinueSignal(Exception):
    """Internal: `continue` of the innermost loop."""
