"""Skynet stdlib module: fs (v0.1.1).

Sandboxed filesystem helpers. Writes are allowed only under
SKYNET_FS_WRITE_ROOT (default: ~/cios/out). See STDLIB_FS.md.

Import with:

    import "fs";

Reads are allowed for ordinary files the process can read. Writes are
allowed only under SKYNET_FS_WRITE_ROOT (default: ~/cios/out). Paths are
resolved; traversal outside the write root is rejected with Err.

Credential-like paths are refused for both read and write: names such as
.env, *.pem, *.key, and well-known secret directories (~/.ssh and the
live krakenbot project trees). Directory walks skip .venv, .git,
__pycache__, node_modules, and those secret names. Symlinks are not
followed.
"""

from __future__ import annotations

import os
from pathlib import Path

from skynet.env import Env
from skynet.errors import SkynetError
from skynet.values import UNIT, Builtin, Module, Result, SkyList, type_name

DEFAULT_WRITE_ROOT = Path.home() / "cios" / "out"

# Live trading bot trees and ssh — never readable or writable through fs.
_DEFAULT_DENY_DIR_NAMES = (
    "kraken-ai-spot-bot-full-integration-1.0.0",
    "kraken-ai-spot-bot-1.1.0-production",
    "kraken_v12_reconstructed",
    "ibkr-forex-ai-production",
    ".ssh",
)

_SKIP_DIR_NAMES = {".git", ".venv", "__pycache__", "node_modules", ".pytest_cache"}

_SECRET_EXACT = {
    ".env",
    ".env.local",
    ".env.production",
    "id_rsa",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    "authorized_keys",
    "known_hosts",
}

_SECRET_SUFFIXES = (".pem", ".key", ".p12", ".pfx")
_SECRET_PREFIXES = (".env.",)
_SECRET_NAME_PARTS = ("secret", "credential", "apikey", "api_key")

_READ_TEXT_MAX = 2 * 1024 * 1024  # 2 MiB


def write_root() -> Path:
    raw = os.environ.get("SKYNET_FS_WRITE_ROOT")
    path = Path(raw).expanduser() if raw else DEFAULT_WRITE_ROOT
    return path.resolve()


def make_fs_module() -> Module:
    env = Env()
    module = Module("fs", env)

    from skynet.env import Binding

    def define(name: str, fn) -> None:
        env.bindings[name] = Binding(Builtin(name, fn), False)

    def sky_write_root(args: list) -> object:
        _arity("write_root", args, 0)
        return Result(True, str(write_root()))

    def sky_exists(args: list) -> object:
        path, err = _resolve_read("exists", args)
        if err is not None:
            return err
        try:
            return Result(True, path.exists())
        except OSError as exc:
            return Result(False, _os_err(exc))

    def sky_is_file(args: list) -> object:
        path, err = _resolve_read("is_file", args)
        if err is not None:
            return err
        try:
            return Result(True, path.is_file())
        except OSError as exc:
            return Result(False, _os_err(exc))

    def sky_is_dir(args: list) -> object:
        path, err = _resolve_read("is_dir", args)
        if err is not None:
            return err
        try:
            return Result(True, path.is_dir())
        except OSError as exc:
            return Result(False, _os_err(exc))

    def sky_size(args: list) -> object:
        path, err = _resolve_read("size", args)
        if err is not None:
            return err
        try:
            if not path.is_file():
                return Result(False, "not a file")
            return Result(True, path.stat().st_size)
        except OSError as exc:
            return Result(False, _os_err(exc))

    def sky_list_dir(args: list) -> object:
        path, err = _resolve_read("list_dir", args)
        if err is not None:
            return err
        try:
            if not path.is_dir():
                return Result(False, "not a directory")
            names = []
            for entry in sorted(path.iterdir(), key=lambda p: p.name):
                if _is_secret_name(entry.name):
                    continue
                names.append(entry.name)
            return Result(True, SkyList(names))
        except OSError as exc:
            return Result(False, _os_err(exc))

    def sky_read_text(args: list) -> object:
        path, err = _resolve_read("read_text", args)
        if err is not None:
            return err
        try:
            if not path.is_file():
                return Result(False, "not a file")
            size = path.stat().st_size
            if size > _READ_TEXT_MAX:
                return Result(False, f"file too large to read ({size} bytes)")
            return Result(True, path.read_text(encoding="utf-8"))
        except UnicodeDecodeError:
            return Result(False, "file is not valid UTF-8")
        except OSError as exc:
            return Result(False, _os_err(exc))

    def sky_write_text(args: list) -> object:
        _arity("write_text", args, 2)
        if type(args[0]) is not str:
            raise SkynetError(f"write_text() path must be str, got {type_name(args[0])}")
        if type(args[1]) is not str:
            raise SkynetError(
                f"write_text() content must be str, got {type_name(args[1])}"
            )
        path, err = _resolve_write(args[0])
        if err is not None:
            return err
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(args[1], encoding="utf-8")
            return Result(True, UNIT)
        except OSError as exc:
            return Result(False, _os_err(exc))

    def sky_join(args: list) -> object:
        if len(args) < 1:
            raise SkynetError("join() expected at least 1 argument, got 0")
        parts = []
        for i, arg in enumerate(args):
            if type(arg) is not str:
                raise SkynetError(f"join() argument {i} must be str, got {type_name(arg)}")
            parts.append(arg)
        return Result(True, str(Path(*parts)))

    def sky_basename(args: list) -> object:
        path = _one_str("basename", args)
        return Result(True, Path(path).name)

    def sky_dirname(args: list) -> object:
        path = _one_str("dirname", args)
        return Result(True, str(Path(path).parent))

    def sky_walk_files(args: list) -> object:
        path, err = _resolve_read("walk_files", args)
        if err is not None:
            return err
        try:
            if not path.exists():
                return Result(False, "path not found")
            found: list[str] = []
            if path.is_file():
                if not _is_secret_name(path.name):
                    found.append(str(path))
                return Result(True, SkyList(found))
            if not path.is_dir():
                return Result(False, "not a file or directory")
            for dirpath, dirnames, filenames in os.walk(path, followlinks=False):
                dirnames[:] = [
                    name
                    for name in dirnames
                    if name not in _SKIP_DIR_NAMES
                    and not _is_secret_name(name)
                    and not _is_denied_dir_name(name)
                ]
                dirnames.sort()
                for name in sorted(filenames):
                    if _is_secret_name(name):
                        continue
                    found.append(str(Path(dirpath) / name))
            return Result(True, SkyList(found))
        except OSError as exc:
            return Result(False, _os_err(exc))

    define("write_root", sky_write_root)
    define("exists", sky_exists)
    define("is_file", sky_is_file)
    define("is_dir", sky_is_dir)
    define("size", sky_size)
    define("list_dir", sky_list_dir)
    define("read_text", sky_read_text)
    define("write_text", sky_write_text)
    define("join", sky_join)
    define("basename", sky_basename)
    define("dirname", sky_dirname)
    define("walk_files", sky_walk_files)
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


def _os_err(exc: OSError) -> str:
    return exc.strerror or str(exc)


def _is_secret_name(name: str) -> bool:
    lower = name.lower()
    if name in _SECRET_EXACT or lower in _SECRET_EXACT:
        return True
    if lower.endswith(_SECRET_SUFFIXES):
        return True
    if lower.startswith(_SECRET_PREFIXES):
        return True
    for part in _SECRET_NAME_PARTS:
        if part in lower:
            return True
    return False


def _is_denied_dir_name(name: str) -> bool:
    return name in _DEFAULT_DENY_DIR_NAMES


def _denied_prefixes() -> list[Path]:
    extra = os.environ.get("SKYNET_FS_DENY_PREFIXES", "")
    prefixes = [Path.home() / name for name in _DEFAULT_DENY_DIR_NAMES]
    prefixes.append(Path.home() / ".ssh")
    if extra:
        for item in extra.split(os.pathsep):
            item = item.strip()
            if item:
                prefixes.append(Path(item).expanduser())
    resolved = []
    for prefix in prefixes:
        try:
            resolved.append(prefix.resolve())
        except OSError:
            resolved.append(prefix)
    return resolved


def _is_under(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _refuse_secret(path: Path) -> str | None:
    if _is_secret_name(path.name):
        return "refused: secret or credential path"
    for prefix in _denied_prefixes():
        if path == prefix or _is_under(path, prefix):
            return "refused: protected path"
    return None


def _resolve_existing_or_parent(raw: str) -> Path:
    path = Path(raw).expanduser()
    # Resolve without requiring the final component to exist (for write).
    parent = path.parent
    try:
        parent = parent.resolve()
    except OSError:
        parent = parent
    return parent / path.name


def _resolve_read(fn_name: str, args: list) -> tuple[Path | None, Result | None]:
    raw = _one_str(fn_name, args)
    try:
        path = Path(raw).expanduser().resolve()
    except OSError as exc:
        return None, Result(False, _os_err(exc))
    refused = _refuse_secret(path)
    if refused:
        return None, Result(False, refused)
    return path, None


def _resolve_write(raw: str) -> tuple[Path | None, Result | None]:
    if _is_secret_name(Path(raw).name):
        return None, Result(False, "refused: secret or credential path")
    path = _resolve_existing_or_parent(raw)
    try:
        # If the file exists, resolve fully; otherwise resolve parent.
        if path.exists():
            path = path.resolve()
        else:
            path = path.parent.resolve() / path.name
    except OSError as exc:
        return None, Result(False, _os_err(exc))
    refused = _refuse_secret(path)
    if refused:
        return None, Result(False, refused)
    root = write_root()
    try:
        root.mkdir(parents=True, exist_ok=True)
        root = root.resolve()
    except OSError as exc:
        return None, Result(False, _os_err(exc))
    if not (_is_under(path, root) or path == root):
        return None, Result(False, "writes are only allowed under the fs write root")
    return path, None
