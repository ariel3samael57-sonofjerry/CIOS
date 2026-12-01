"""Skynet stdlib module: hash (v0.1.1).

SHA-256 for strings and files. See STDLIB_HASH.md.

Import with:

    import "hash";
    let digest = hash.sha256("hello");
    let file_digest = unwrap(hash.sha256_file("/path/to/file"));

`sha256` is pure: it returns the hex digest of the UTF-8 encoding of the
string. `sha256_file` streams the file (it never loads the whole file
into memory) and returns a Result: Err for a missing file, a directory,
or a refused path. Credential-like paths are refused the same way `fs`
refuses them -- a hash of a secret still lets an attacker verify guesses
-- so the sandbox rules live in one place (skynet.stdlib_fs).
"""

from __future__ import annotations

import hashlib

from skynet.env import Binding, Env
from skynet.errors import SkynetError
from skynet.stdlib_fs import _os_err, _resolve_read
from skynet.values import Builtin, Module, Result, type_name

_CHUNK = 64 * 1024


def make_hash_module() -> Module:
    env = Env()
    module = Module("hash", env)

    def define(name: str, fn) -> None:
        env.bindings[name] = Binding(Builtin(name, fn), False)

    def sky_sha256(args: list) -> object:
        text = _one_str("sha256", args)
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def sky_sha256_file(args: list) -> object:
        path, err = _resolve_read("sha256_file", args)
        if err is not None:
            return err
        try:
            if not path.exists():
                return Result(False, "file not found")
            if not path.is_file():
                return Result(False, "not a file")
            digest = hashlib.sha256()
            with open(path, "rb") as handle:
                while True:
                    chunk = handle.read(_CHUNK)
                    if not chunk:
                        break
                    digest.update(chunk)
            return Result(True, digest.hexdigest())
        except OSError as exc:
            return Result(False, _os_err(exc))

    define("sha256", sky_sha256)
    define("sha256_file", sky_sha256_file)
    return module


def _one_str(name: str, args: list) -> str:
    _arity(name, args, 1)
    if type(args[0]) is not str:
        raise SkynetError(f"{name}() expected str, got {type_name(args[0])}")
    return args[0]


def _arity(name: str, args: list, expected: int) -> None:
    if len(args) != expected:
        word = "argument" if expected == 1 else "arguments"
        raise SkynetError(f"{name}() expected {expected} {word}, got {len(args)}")
