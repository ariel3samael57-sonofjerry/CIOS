#!/usr/bin/env python3
"""SEAL 3.5.0 — Language Server Protocol implementation (stdio).

Diagnostics come from the real lexer/parser/checker: on didOpen,
didChange, and didSave the document text is lexed, parsed, and
checked, and the result is published as textDocument/publishDiagnostics.
`use` imports are resolved from disk relative to the document's file
when the document has a file URI, so multi-file programs do not get
false "undefined function" diagnostics. Document formatting is served
from seal_format (textDocument/formatting).

Run: ``python3 lsp.py`` or ``python3 sealc.py lsp``.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ast_nodes import SEAL_VERSION, SealError  # noqa: E402
from lexer import Lexer  # noqa: E402
from parser import Parser  # noqa: E402
from interp import check_program  # noqa: E402

SEVERITY_ERROR = 1


def read_message(stream=None):
    """Read one LSP message from a binary or text stream."""
    stream = stream or sys.stdin
    headers = {}
    while True:
        line = stream.readline()
        if not line:
            return None
        if isinstance(line, bytes):
            line = line.decode("utf-8")
        if line in ("\r\n", "\n"):
            break
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()
    length = int(headers.get("content-length", "0"))
    if length <= 0:
        return None
    body = stream.read(length)
    if isinstance(body, bytes):
        body = body.decode("utf-8")
    return json.loads(body)


def send_message(message, stream=None):
    """Write one LSP message to a binary or text stream.

    Content-Length counts UTF-8 bytes, not characters.
    """
    stream = stream or sys.stdout
    body = json.dumps(message, separators=(",", ":")).encode("utf-8")
    payload = b"Content-Length: " + str(len(body)).encode("ascii") + b"\r\n\r\n" + body
    try:
        stream.write(payload)
    except TypeError:  # text stream (e.g. StringIO in tests)
        stream.write(payload.decode("utf-8"))
    stream.flush()


def handle_initialize(params):
    return {
        "capabilities": {
            "textDocumentSync": 1,  # full document sync
            "documentFormattingProvider": True,
        },
        "serverInfo": {"name": "SEAL LSP", "version": SEAL_VERSION},
    }


def handle_shutdown(params):
    return None


def _uri_to_path(uri: str) -> Path | None:
    if not uri.startswith("file://"):
        return None
    try:
        return Path(unquote(urlparse(uri).path))
    except Exception:
        return None


def _guess_line(source: str, err: SealError) -> int:
    """Best-effort 0-based line for an error without location info.

    The checker does not attach locations (AST nodes carry none), but
    its messages usually name the offending identifier in quotes, e.g.
    "undefined function 'foo'". Point at the first line that mentions
    that identifier as a whole word; fall back to line 0.
    """
    if err.line is not None:
        return max(0, err.line - 1)
    m = re.search(r"'([A-Za-z_][A-Za-z0-9_]*)'", err.message or "")
    if m:
        name = m.group(1)
        for i, line in enumerate(source.splitlines()):
            if re.search(rf"\b{re.escape(name)}\b", line):
                return i
    return 0


def _diagnostic(source: str, err: SealError) -> dict:
    line = _guess_line(source, err)
    col = max(0, (err.col or 1) - 1) if err.line is not None else 0
    # Keep the hint lines from SealError.format(); drop the location
    # prefix (the range already carries it) and stack frames.
    message = err.message or str(err)
    for extra in str(err).splitlines()[1:]:
        if extra.strip().startswith("hint:"):
            message += "\n" + extra.strip()
    return {
        "range": {
            "start": {"line": line, "character": col},
            "end": {"line": line, "character": col + 1},
        },
        "severity": SEVERITY_ERROR,
        "source": "sealc",
        "message": message,
    }


def _program_with_buffer(buf_program, path: Path):
    """Merge an open document's buffer text with its on-disk context.

    If the document belongs to a Seal.toml project, load the project
    and swap the on-disk copy of this document for the buffer text, so
    diagnostics reflect unsaved edits without losing project names. If
    it is not in a project, resolve its `use` imports from disk.
    """
    # Lazy import: sealc.py imports this module for `sealc lsp`.
    import sealc

    path = path.resolve()
    for parent in [path.parent, *path.parents]:
        if (parent / "Seal.toml").is_file():
            try:
                program, _cfg = sealc.load_project(parent)
            except SealError:
                break
            mine = str(path)
            origins = {f.origin for f in program.functions}
            origins |= {mf.origin for m in program.modules
                        for mf in m.functions}
            if mine in origins:
                program.functions = [f for f in program.functions
                                     if f.origin != mine]
                program.modules = [
                    m for m in program.modules
                    if not any(mf.origin == mine for mf in m.functions)]
                return sealc.merge_programs(program, buf_program)
            break
    merged = buf_program
    for use in buf_program.uses:
        target = (path.parent / use.path).resolve()
        if target.is_file():
            merged = sealc.merge_programs(merged, sealc.load_and_resolve(target))
    return merged


def diagnose(source: str, path: Path | None = None) -> list[dict]:
    """Lex, parse, and check one document; return LSP diagnostics.

    ``path`` is the document's file on disk (when known): `use`
    imports and Seal.toml project files are resolved from disk so
    multi-file programs check the same way `sealc check` does, while
    the document itself is checked from its buffer text.
    """
    try:
        buf_program = Parser(Lexer(source).tokenize()).parse()
    except SealError as err:
        return [_diagnostic(source, err)]
    try:
        program = (buf_program if path is None
                   else _program_with_buffer(buf_program, path))
        check_program(program)
    except SealError as err:
        return [_diagnostic(source, err)]
    return []


class Server:
    """Stateful LSP session: open documents + the message loop."""

    def __init__(self, instream=None, outstream=None):
        self.instream = instream if instream is not None else sys.stdin.buffer
        self.outstream = outstream if outstream is not None else sys.stdout.buffer
        self.documents: dict[str, str] = {}
        self.shutdown_received = False

    def send(self, message):
        send_message(message, self.outstream)

    def result(self, request_id, value):
        self.send({"jsonrpc": "2.0", "id": request_id, "result": value})

    def error(self, request_id, code, message):
        self.send({"jsonrpc": "2.0", "id": request_id,
                   "error": {"code": code, "message": message}})

    def publish_diagnostics(self, uri):
        text = self.documents.get(uri)
        if text is None:
            return
        self.send({
            "jsonrpc": "2.0",
            "method": "textDocument/publishDiagnostics",
            "params": {"uri": uri,
                       "diagnostics": diagnose(text, _uri_to_path(uri))},
        })

    def clear_diagnostics(self, uri):
        self.send({
            "jsonrpc": "2.0",
            "method": "textDocument/publishDiagnostics",
            "params": {"uri": uri, "diagnostics": []},
        })

    def handle(self, message):
        method = message.get("method")
        request_id = message.get("id")
        params = message.get("params") or {}
        if method == "initialize":
            self.result(request_id, handle_initialize(params))
        elif method == "initialized":
            pass  # notification; nothing to do
        elif method == "shutdown":
            self.shutdown_received = True
            self.result(request_id, handle_shutdown(params))
        elif method == "exit":
            return False
        elif method == "textDocument/didOpen":
            doc = params.get("textDocument", {})
            self.documents[doc.get("uri", "")] = doc.get("text", "")
            self.publish_diagnostics(doc.get("uri", ""))
        elif method == "textDocument/didChange":
            uri = params.get("textDocument", {}).get("uri", "")
            changes = params.get("contentChanges") or []
            if changes:
                # Full sync: the last change holds the whole document.
                self.documents[uri] = changes[-1].get("text", "")
            self.publish_diagnostics(uri)
        elif method == "textDocument/didSave":
            uri = params.get("textDocument", {}).get("uri", "")
            if "text" in params:
                self.documents[uri] = params["text"]
            elif uri not in self.documents:
                path = _uri_to_path(uri)
                if path is not None and path.is_file():
                    self.documents[uri] = path.read_text(encoding="utf-8")
            self.publish_diagnostics(uri)
        elif method == "textDocument/didClose":
            uri = params.get("textDocument", {}).get("uri", "")
            self.documents.pop(uri, None)
            self.clear_diagnostics(uri)
        elif method == "textDocument/formatting":
            uri = params.get("textDocument", {}).get("uri", "")
            text = self.documents.get(uri)
            if text is None:
                self.result(request_id, [])
                return True
            try:
                import seal_format

                formatted = seal_format.format_seal_source(text)
            except SealError as err:
                self.error(request_id, -32603, f"cannot format: {err.message}")
                return True
            if formatted == text:
                self.result(request_id, [])
                return True
            lines = text.splitlines()
            last = max(0, len(lines) - 1)
            self.result(request_id, [{
                "range": {"start": {"line": 0, "character": 0},
                          "end": {"line": last,
                                  "character": len(lines[last]) if lines else 0}},
                "newText": formatted,
            }])
        elif request_id is not None:
            self.error(request_id, -32601, "Method not found")
        return True

    def run(self):
        while True:
            try:
                message = read_message(self.instream)
            except Exception as exc:  # malformed frame: log and keep going
                print(f"lsp error: {exc}", file=sys.stderr)
                continue
            if message is None:
                break
            try:
                if not self.handle(message):
                    break
            except Exception as exc:  # never let one message kill the server
                print(f"lsp error: {exc}", file=sys.stderr)
                if message.get("id") is not None:
                    try:
                        self.error(message["id"], -32603, str(exc))
                    except Exception:
                        pass
        return 0 if self.shutdown_received else 1


def main():
    return Server().run()


if __name__ == "__main__":
    sys.exit(main())
