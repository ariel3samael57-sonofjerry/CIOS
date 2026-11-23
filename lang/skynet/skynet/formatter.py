"""Canonical formatter for Skynet (.sky) source files.

Token-based, following the AI-lang formatter pattern
(contrib/ai-lang/src/formatter.ts): the source is lexed with the real
Skynet lexer (so strings and comments are handled exactly as the compiler
sees them), then the tokens are re-emitted with canonical spacing and
indentation.

Rules:
- 4-space indent, matching the examples in examples/.
- One statement per line; `{` opens a block on the same line, `}` closes
  on its own line. `} else {` / `} else if (...) {` stay together.
- `{` in expression position (after `=`, `(`, `[`, `,`, `:`, `return`, a
  binary operator, or `?`) is a map literal and stays inline, with spaces
  inside the braces (`{ "a": 1 }`); anywhere else it opens a block. A `{`
  at the start of a statement is a block: the parser treats it that way
  too (parser._statement). Empty blocks and maps are `{}`.
- Binary operators, `=`, `:` and `,` are spaced; no space before `,`
  `;` `)` `]` `.` `?`, none after `(` `[` `.`. `-` after a value is
  binary (spaced); otherwise it is unary (no space after it).
- `//` and `/* */` comments are preserved: a trailing comment stays on
  its line, a standalone comment keeps its place. A multi-line block
  comment that starts on a code line moves to its own lines after it,
  and a block comment between two tokens on one line moves to the end
  of that line. Comments are never dropped: if the formatter cannot
  place one, it raises instead of losing it.
- Blank lines collapse to at most one, and never directly after `{` or
  before `}`.
- Multi-line calls, lists, and map literals keep their line breaks (a
  newline in the original source inside parens, brackets, map braces, or
  a block is kept).
- Exactly one trailing newline; no trailing whitespace.

Formatting invalid code throws the lexer's SkynetError (for example an
unterminated string); the formatter never silently mangles input.
"""

from __future__ import annotations

import sys
from pathlib import Path

from skynet.errors import SkynetError
from skynet.lexer import Lexer, Token, TokenKind

INDENT = "    "

_NO_SPACE_BEFORE = frozenset(
    [
        TokenKind.COMMA,
        TokenKind.SEMI,
        TokenKind.RPAREN,
        TokenKind.RBRACKET,
        TokenKind.DOT,
        TokenKind.QUESTION,
        TokenKind.COLON,
    ]
)

_NO_SPACE_AFTER = frozenset(
    [
        TokenKind.LPAREN,
        TokenKind.LBRACKET,
        TokenKind.DOT,
    ]
)

# Tokens after which `(` / `[` open a call or index (no space).
_CALL_OPEN_PREV = frozenset(
    [
        TokenKind.IDENT,
        TokenKind.RPAREN,
        TokenKind.RBRACKET,
        TokenKind.RBRACE,
        TokenKind.OK,
        TokenKind.ERR,
        TokenKind.FN,
    ]
)

# Tokens that end a value, so a following `-` is binary, not unary.
_VALUE_END = frozenset(
    [
        TokenKind.IDENT,
        TokenKind.INT,
        TokenKind.FLOAT,
        TokenKind.STRING,
        TokenKind.TRUE,
        TokenKind.FALSE,
        TokenKind.RPAREN,
        TokenKind.RBRACKET,
        TokenKind.RBRACE,
        TokenKind.QUESTION,
    ]
)

# Tokens that continue an expression after a block's `}`, so the formatter
# must not put a newline between `}` and them (`};`, `},`, `}()`, `} + 1`).
_CONTINUES_AFTER_BLOCK = frozenset(
    [
        TokenKind.SEMI,
        TokenKind.COMMA,
        TokenKind.RPAREN,
        TokenKind.RBRACKET,
        TokenKind.RBRACE,
        TokenKind.LPAREN,
        TokenKind.LBRACKET,
        TokenKind.DOT,
        TokenKind.QUESTION,
        TokenKind.COLON,
        TokenKind.PLUS,
        TokenKind.MINUS,
        TokenKind.STAR,
        TokenKind.SLASH,
        TokenKind.PERCENT,
        TokenKind.EQEQ,
        TokenKind.BANGEQ,
        TokenKind.LT,
        TokenKind.LTE,
        TokenKind.GT,
        TokenKind.GTE,
        TokenKind.AND,
        TokenKind.OR,
    ]
)

# `{` after one of these is a map literal; anywhere else it opens a block.
_MAP_PREV = frozenset(
    [
        TokenKind.EQ,
        TokenKind.LPAREN,
        TokenKind.LBRACKET,
        TokenKind.COMMA,
        TokenKind.COLON,
        TokenKind.RETURN,
        TokenKind.NOT,
        TokenKind.AND,
        TokenKind.OR,
        TokenKind.PLUS,
        TokenKind.MINUS,
        TokenKind.STAR,
        TokenKind.SLASH,
        TokenKind.PERCENT,
        TokenKind.EQEQ,
        TokenKind.BANGEQ,
        TokenKind.LT,
        TokenKind.LTE,
        TokenKind.GT,
        TokenKind.GTE,
        TokenKind.QUESTION,
    ]
)


def _escape_string(value: str) -> str:
    """Re-quote a decoded string value (the lexer strips quotes/escapes)."""
    out = value.replace("\\", "\\\\").replace('"', '\\"')
    out = out.replace("\n", "\\n").replace("\t", "\\t").replace("\r", "\\r")
    return '"' + out + '"'


def _token_text(token: Token) -> str:
    if token.kind is TokenKind.STRING:
        return _escape_string(token.value)
    return token.lexeme


def _collect_comments(source: str) -> dict[int, list[tuple[str, int]]]:
    """Map start line -> [(comment text, end line)] for `//` and `/* */`.

    String-aware: comment markers inside string literals are not comments.
    The lexer has already validated the source by the time this runs, so
    strings and block comments are well-formed here.
    """
    comments: dict[int, list[tuple[str, int]]] = {}
    line = 1
    i = 0
    n = len(source)
    in_string = False
    while i < n:
        ch = source[i]
        if in_string:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            i += 1
            continue
        if ch == "\n":
            line += 1
            i += 1
            continue
        if ch == "\r":
            # CRLF counts as one newline; the lexer treats it the same way.
            if i + 1 < n and source[i + 1] == "\n":
                i += 1
            line += 1
            i += 1
            continue
        if ch == "/" and i + 1 < n and source[i + 1] == "/":
            end = source.find("\n", i)
            if end == -1:
                end = n
            comments.setdefault(line, []).append((source[i:end].rstrip(), line))
            i = end
            continue
        if ch == "/" and i + 1 < n and source[i + 1] == "*":
            end = source.find("*/", i + 2)
            if end == -1:
                # Unreachable: the lexer already rejected unterminated
                # block comments, but never loop forever on bad input.
                end = n - 2
            text = source[i : end + 2]
            end_line = line + text.count("\n")
            comments.setdefault(line, []).append((text, end_line))
            line = end_line
            i = end + 2
            continue
        i += 1
    return comments


class _Formatter:
    def __init__(self, source: str, filename: str) -> None:
        self.tokens = [
            token
            for token in Lexer(source, filename).tokenize()
            if token.kind is not TokenKind.EOF
        ]
        self.comments = _collect_comments(source)
        self.lines: list[str] = []
        self.cur = ""
        self.indent = 0
        self.paren = 0
        self.bracket = 0
        self.map_depth = 0
        self.brace_stack: list[str] = []  # "block" or "map"
        self.prev: Token | None = None
        self.prev_unary_minus = False
        self.at_line_start = True
        self.after_open_brace = False

    def _indent_str(self) -> str:
        return INDENT * (self.indent + self.paren + self.bracket + self.map_depth)

    def _take_comments(self, line: int) -> list[tuple[str, int]]:
        return self.comments.pop(line, [])

    def _has_comment_on_lines(self, first: int, last: int) -> bool:
        """True when any comment starts on a line in [first, last)."""
        return any(ln in self.comments for ln in range(first, last))

    def _comment_pending_before(self, token: Token) -> bool:
        """True when a comment sits on/after the previous token's line
        and before this token's line, so the token must not be joined
        onto the previous line (the comment would have nowhere to go)."""
        if self.prev is None or token.line <= self.prev.line:
            return False
        return self._has_comment_on_lines(self.prev.line, token.line)

    def _push_comment(self, text: str) -> None:
        for part in text.split("\n"):
            self.lines.append(self._indent_str() + part.rstrip())

    def _emit_standalone_comments(self, from_line: int, to_line: int) -> int:
        last = from_line
        for ln in range(from_line + 1, to_line):
            for text, end_line in self._take_comments(ln):
                if ln - last >= 2 and self.lines and not self.after_open_brace:
                    self.lines.append("")
                self._push_comment(text)
                last = end_line
        return last

    def _newline(self, next_token: Token | None) -> None:
        anchor = self.prev.line if self.prev is not None else 0
        if self.prev is not None:
            for text, end_line in self._take_comments(self.prev.line):
                if "\n" not in text:
                    self.cur = text if self.cur == "" else self.cur + " " + text
                else:
                    # A multi-line block comment that starts on a code line
                    # moves to its own lines after it.
                    if self.cur != "":
                        self.lines.append(self.cur.rstrip())
                        self.cur = ""
                    self._push_comment(text)
                    anchor = end_line
        if self.cur != "":
            self.lines.append(self.cur.rstrip())
        self.cur = ""
        self.at_line_start = True
        if next_token is not None and self.prev is not None:
            anchor = self._emit_standalone_comments(anchor, next_token.line)
            if (
                next_token.line - anchor >= 2
                and next_token.kind is not TokenKind.RBRACE
                and not self.after_open_brace
                and self.lines
            ):
                self.lines.append("")

    def _needs_space(self, cur: Token) -> bool:
        prev = self.prev
        if prev is None:
            return False
        if self.prev_unary_minus:
            return False
        if cur.kind in _NO_SPACE_BEFORE:
            return False
        if prev.kind in _NO_SPACE_AFTER:
            return False
        if cur.kind in (TokenKind.LPAREN, TokenKind.LBRACKET):
            return prev.kind not in _CALL_OPEN_PREV
        return True

    def _emit(self, token: Token) -> None:
        unary_minus = token.kind is TokenKind.MINUS and (
            self.prev is None or self.prev.kind not in _VALUE_END
        )
        if self.at_line_start:
            self.cur = self._indent_str()
            self.at_line_start = False
        elif self._needs_space(token):
            self.cur += " "
        self.cur += _token_text(token)
        self.prev = token
        self.prev_unary_minus = unary_minus
        self.after_open_brace = False

    def _break_before(self, token: Token) -> None:
        """Newline before `token`, flushing any comments in the way."""
        if not self.at_line_start:
            self._newline(token)
        elif self.prev is not None:
            self._emit_standalone_comments(self.prev.line, token.line)

    def format(self) -> str:
        if not self.tokens:
            # Comment-only (or empty) input: keep the comments, one per line.
            kept = [
                part
                for _, group in sorted(self.comments.items())
                for text, _ in group
                for part in text.split("\n")
            ]
            return "\n".join(kept) + "\n" if kept else "\n"

        # Header comments before the first token.
        first = self.tokens[0]
        last = 0
        for ln in range(1, first.line):
            for text, end_line in self._take_comments(ln):
                if ln - last >= 2 and self.lines:
                    self.lines.append("")
                for part in text.split("\n"):
                    self.lines.append(part.rstrip())
                last = end_line
        if last > 0 and first.line - last >= 2:
            self.lines.append("")

        tokens = self.tokens
        i = 0
        while i < len(tokens):
            tok = tokens[i]
            nxt = tokens[i + 1] if i + 1 < len(tokens) else None
            kind = tok.kind
            if kind is TokenKind.LBRACE:
                if (
                    nxt is not None
                    and nxt.kind is TokenKind.RBRACE
                    and not self._has_comment_on_lines(tok.line + 1, nxt.line)
                    and not self._comment_pending_before(tok)
                ):
                    # Empty block/map: `{}` stays together.
                    self._emit(tok)
                    i += 1
                    self.cur += _token_text(tokens[i])
                    self.prev = tokens[i]
                    self.prev_unary_minus = False
                    self.after_open_brace = False
                else:
                    if self._comment_pending_before(tok):
                        self._break_before(tok)
                    if self.prev is not None and self.prev.kind in _MAP_PREV:
                        self.brace_stack.append("map")
                        self.map_depth += 1
                        self._emit(tok)
                    else:
                        self.brace_stack.append("block")
                        self._emit(tok)
                        self.indent += 1
                        self.after_open_brace = True
                        self._newline(nxt)
            elif kind is TokenKind.RBRACE:
                popped = self.brace_stack.pop() if self.brace_stack else "block"
                if popped == "map":
                    if self.prev is not None and tok.line > self.prev.line:
                        self._break_before(tok)
                    self.map_depth = max(0, self.map_depth - 1)
                    self._emit(tok)
                else:
                    self.indent = max(0, self.indent - 1)
                    if self.prev is not None and tok.line > self.prev.line:
                        self._break_before(tok)
                    self._emit(tok)
                    if nxt is not None and nxt.kind is TokenKind.ELSE:
                        if self._has_comment_on_lines(tok.line, nxt.line):
                            # A comment between `}` and `else` keeps them apart.
                            self._newline(nxt)
                        else:
                            i += 1
                            self._emit(tokens[i])
                            after = tokens[i + 1] if i + 1 < len(tokens) else None
                            if after is not None and after.kind is TokenKind.IF:
                                if not self._has_comment_on_lines(
                                    tokens[i].line, after.line
                                ):
                                    i += 1
                                    self._emit(tokens[i])
                    elif nxt is None or nxt.kind not in _CONTINUES_AFTER_BLOCK:
                        self._newline(nxt)
            elif kind is TokenKind.SEMI:
                # `;` joins the previous line unless a comment sits between
                # them (`let x = 1 // c\n;` keeps the `;` on its own line).
                if self._comment_pending_before(tok):
                    self._break_before(tok)
                self._emit(tok)
                self._newline(nxt)
            elif kind is TokenKind.LPAREN:
                if self._comment_pending_before(tok):
                    self._break_before(tok)
                self.paren += 1
                self._emit(tok)
            elif kind is TokenKind.RPAREN:
                if self.prev is not None and tok.line > self.prev.line:
                    self._break_before(tok)
                self.paren = max(0, self.paren - 1)
                self._emit(tok)
            elif kind is TokenKind.LBRACKET:
                if self._comment_pending_before(tok):
                    self._break_before(tok)
                self.bracket += 1
                self._emit(tok)
            elif kind is TokenKind.RBRACKET:
                if self.prev is not None and tok.line > self.prev.line:
                    self._break_before(tok)
                self.bracket = max(0, self.bracket - 1)
                self._emit(tok)
            else:
                # Keep the author's line break inside parens, brackets,
                # map braces, or a block -- and always break when a comment
                # sits between this token and the previous one.
                if (
                    self.prev is not None
                    and tok.line > self.prev.line
                    and not self.at_line_start
                    and (
                        self.paren > 0
                        or self.bracket > 0
                        or self.map_depth > 0
                        or self.indent > 0
                        or self._comment_pending_before(tok)
                    )
                ):
                    self._newline(tok)
                self._emit(tok)
            i += 1

        self._newline(None)

        # Trailing comments after the last token.
        last_line = self.prev.line if self.prev is not None else 0
        trailing = sorted(
            (ln, group) for ln, group in self.comments.items() if ln > last_line
        )
        prev_out = last_line
        for ln, group in trailing:
            for text, end_line in group:
                if ln - prev_out >= 2 and self.lines:
                    self.lines.append("")
                self._push_comment(text)
                prev_out = end_line
            del self.comments[ln]

        if self.comments:
            # Every comment must have been placed by now; anything left is
            # a formatter bug. Fail loudly rather than drop a comment.
            lines = sorted(self.comments)
            raise RuntimeError(
                f"formatter dropped comments on line(s) {lines}; refusing to continue"
            )

        while self.lines and self.lines[0] == "":
            self.lines.pop(0)
        cleaned: list[str] = []
        for line in self.lines:
            if line == "" and (not cleaned or cleaned[-1] == ""):
                continue
            cleaned.append(line)
        while cleaned and cleaned[-1] == "":
            cleaned.pop()
        return "\n".join(cleaned) + "\n"


def format_sky(source: str, filename: str = "<input>") -> str:
    """Format Skynet source canonically. Raises SkynetError on bad input."""
    return _Formatter(source, filename).format()


def is_formatted(source: str, filename: str = "<input>") -> bool:
    """True when `source` is already in canonical form."""
    return format_sky(source, filename) == source


def main(argv: list[str] | None = None) -> int:
    """`python -m skynet fmt [--check] [-w|--write] <file.sky>...`.

    Default prints the formatted source to stdout; `--check` reports files
    that need formatting (exit 1); `-w`/`--write` rewrites files in place.
    """
    if argv is None:
        args = sys.argv[1:]
    else:
        args = list(argv)
    check = "--check" in args
    write = "-w" in args or "--write" in args
    files = [a for a in args if a not in ("--check", "-w", "--write")]
    if not files or any(f.startswith("-") for f in files):
        sys.stderr.write(
            "usage: python -m skynet fmt [--check] [-w|--write] <file.sky>...\n"
        )
        return 2
    if check and write:
        sys.stderr.write("error: --check and --write are mutually exclusive\n")
        return 2
    rc = 0
    for f in files:
        path = Path(f)
        if not path.is_file():
            sys.stderr.write(f"error: file not found: {f}\n")
            return 2
        try:
            source = path.read_text()
        except OSError as err:
            sys.stderr.write(f"error: cannot read {f}: {err}\n")
            return 2
        try:
            out = format_sky(source, f)
        except SkynetError as err:
            sys.stderr.write(err.format() + "\n")
            return 1
        if check:
            if out != source:
                sys.stderr.write(f"{f}: needs formatting\n")
                rc = 1
        elif write:
            if out != source:
                path.write_text(out)
        else:
            sys.stdout.write(out)
    return rc


if __name__ == "__main__":
    sys.exit(main())
