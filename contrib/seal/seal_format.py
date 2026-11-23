#!/usr/bin/env python3
"""Real SEAL formatter (SEAL 3.5.0).

Replaces seal_format.seal, which was written in a Lisp/Scheme dialect
and formatted S-expressions, not Seal.

Token-based: lexes with the real lexer (so braces inside strings never
count as block delimiters), re-emits each line with canonical spacing
and 4-space indentation, and preserves ``//`` comments and blank lines
(runs of blank lines collapse to one). Line breaks are preserved: the
formatter never joins or splits lines, so a one-line function stays
one line. Refuses code that does not lex/parse (like gofmt) instead of
mangling it. Idempotent: formatting formatted output changes nothing.

Usage: ``python3 seal_format.py [--check] <file.seal> ...``
Also available as ``sealc fmt`` (which delegates here).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ast_nodes import SealError  # noqa: E402
from lexer import Lexer  # noqa: E402
from parser import Parser  # noqa: E402

INDENT = "    "

BINARY_OPS = {
    "+", "-", "*", "/", "%", "==", "!=", "<", "<=", ">", ">=", "&&", "||",
    "&", "|", "^", "<<", ">>", "=", "=>", "->",
}
KEYWORD_KINDS = {
    "FN", "LET", "MUT", "RETURN", "PRINT", "IF", "ELSE", "WHILE", "TRUE",
    "FALSE", "STRUCT", "FOR", "IN", "BREAK", "CONTINUE", "ENUM", "MOD",
    "MATCH", "EXTERN", "EXPORT", "UNSAFE", "USE", "PUB",
}


def _is_word(tok) -> bool:
    return tok.kind in ("IDENT", "INT", "NUMBER", "STRING") or tok.kind in KEYWORD_KINDS


def _can_end_expr(tok) -> bool:
    """Could this token end an expression? Decides unary vs binary - * &."""
    if tok is None:
        return False
    if tok.kind in ("IDENT", "INT", "NUMBER", "STRING"):
        return True
    return tok.kind in (")", "]", "}")


def _escape_string(value: str) -> str:
    out = []
    for ch in value:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\r":
            out.append("\\r")
        else:
            out.append(ch)
    return "".join(out)


def _token_text(tok) -> str:
    if tok.kind == "STRING":
        return '"' + _escape_string(tok.value) + '"'
    return tok.value


def _space_before(prev, cur, prev_unary: bool) -> bool:
    # Compare token KIND, not value: a STRING token's value may be "{",
    # "+", ... and must never be treated as punctuation or an operator.
    # (Punctuation tokens have kind == value; keywords keep kind UPPER.)
    if prev is None:
        return False
    p, c = prev.kind, cur.kind
    if c in (",", ";", ")", "]", ":", ".", "..", "::"):
        return False
    if p in ("(", "[", ".", "..", "::"):
        return False
    if p in ("!", "~") or prev_unary:
        return False
    if c == "(":
        # No space for calls (f(), print()) or nested opens; space after
        # operators, keywords (if/while/return), and other punctuation.
        return p not in ("IDENT", "PRINT", "(", "[")
    if c == "[":
        # Indexing (a[0]) has no space; a literal after an operator,
        # keyword (in/return), or punctuation does: = [1], in [1].
        return not _can_end_expr(prev) and p not in ("(", "[")
    if c == "{":
        return True
    if p == "{":
        return c != "}"
    if c == "}":
        return p != "}"
    if p == "}":
        return True
    if c in BINARY_OPS or p in BINARY_OPS:
        return True
    if p in (",", ":", ";"):
        return True
    if _is_word(prev) and _is_word(cur):
        return True
    return False


def _emit_line(tokens) -> str:
    parts: list[str] = []
    prev = None
    prev_unary = False
    for tok in tokens:
        unary = tok.kind in ("-", "*", "&") and not _can_end_expr(prev)
        if _space_before(prev, tok, prev_unary):
            parts.append(" ")
        parts.append(_token_text(tok))
        prev, prev_unary = tok, unary
    return "".join(parts)


def _split_comment(line: str) -> tuple[str, str]:
    """Split a line into (code, // comment), respecting string literals."""
    in_str = False
    i = 0
    while i < len(line):
        ch = line[i]
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "/" and i + 1 < len(line) and line[i + 1] == "/":
            return line[:i].rstrip(), line[i:].rstrip()
        i += 1
    return line.rstrip(), ""


def format_seal_source(src: str) -> str:
    """Format Seal source. Raises SealError if it does not lex/parse."""
    tokens = Lexer(src).tokenize()
    Parser(tokens).parse()  # validate; formatting works from the tokens
    by_line: dict[int, list] = {}
    for tok in tokens:
        if tok.kind == "EOF":
            continue
        by_line.setdefault(tok.line, []).append(tok)
    lines = src.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    depth = 0
    blank_run = 0
    for lineno, raw in enumerate(lines, 1):
        code, comment = _split_comment(raw)
        toks = by_line.get(lineno, [])
        if not toks and not comment:
            blank_run += 1
            if blank_run <= 1 and out:
                out.append("")
            continue
        blank_run = 0
        leading_closes = 0
        for tok in toks:
            if tok.kind == "}":
                leading_closes += 1
            else:
                break
        indent = max(0, depth - leading_closes)
        text = _emit_line(toks)
        if comment:
            text = f"{text}  {comment}" if text else comment
        out.append((INDENT * indent) + text if text else "")
        opens = sum(1 for t in toks if t.kind == "{")
        closes = sum(1 for t in toks if t.kind == "}")
        depth = max(0, depth + opens - closes)
    while out and out[-1] == "":
        out.pop()
    text = "\n".join(out)
    return text + "\n" if text else ""


def format_seal_file(path, write: bool = True) -> str:
    path = Path(path)
    src = path.read_text(encoding="utf-8")
    formatted = format_seal_source(src)
    if write and formatted != src:
        path.write_text(formatted, encoding="utf-8")
    return formatted


def main(argv: list[str]) -> int:
    check = "--check" in argv
    paths = [a for a in argv[1:] if not a.startswith("--")]
    if not paths:
        print("usage: seal_format [--check] <file.seal> ...", file=sys.stderr)
        return 2
    changed = 0
    for raw in paths:
        path = Path(raw)
        if not path.is_file():
            print(f"skip {path}: not a file", file=sys.stderr)
            continue
        try:
            formatted = format_seal_file(path, write=not check)
        except SealError as err:
            print(f"sealc: {path}: {err}", file=sys.stderr)
            return 1
        original = path.read_text(encoding="utf-8")
        if formatted != original:
            changed += 1
            print(f"would format {path}" if check else f"formatted {path}")
        else:
            print(f"ok {path}")
    if check and changed:
        print(f"fmt check: {changed} file(s) need formatting")
        return 1
    print(f"fmt: {len(paths)} file(s), {changed} changed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
