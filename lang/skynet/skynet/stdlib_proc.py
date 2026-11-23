"""Skynet stdlib module: proc (v0.1.1).

Run a child process and capture its output. See STDLIB_PROC.md.

Import with:

    import "proc";
    let r = unwrap(proc.run(["/bin/echo", "hi"]));
    print(r["code"]);    // 0
    print(r["stdout"]);  // "hi\n"

There is no shell: argv is a list of strings passed directly to exec, so
metacharacters are never interpreted. stdin is closed (/dev/null). The
child gets the reduced environment from skynet.childenv -- no cloud or
exchange tokens. Output is capped at 1 MiB per stream; `truncated` says
whether the cap was hit. The default timeout is 60s (SKYNET_PROC_TIMEOUT
or a second argument, capped at 600s).

A non-zero exit is not an error: `run` returns Ok with the exit code in
the map, so the caller decides what a failure means. Only spawn failures
(missing binary, bad argv), timeouts, and invalid timeouts are Err.
"""

from __future__ import annotations

import os
import subprocess

from skynet.childenv import child_env
from skynet.env import Binding, Env
from skynet.errors import SkynetError
from skynet.values import Builtin, Module, Result, SkyList, SkyMap, type_name

DEFAULT_TIMEOUT = 60
MAX_TIMEOUT = 600
MAX_OUTPUT_CHARS = 1024 * 1024


def make_proc_module() -> Module:
    env = Env()
    module = Module("proc", env)

    def define(name: str, fn) -> None:
        env.bindings[name] = Binding(Builtin(name, fn), False)

    def sky_run(args: list) -> object:
        if len(args) not in (1, 2):
            raise SkynetError(f"run() expected 1 or 2 arguments, got {len(args)}")
        argv = _argv(args[0])
        if argv == []:
            return Result(False, "run() argv must not be empty")
        timeout = _timeout()
        if len(args) == 2:
            if type(args[1]) is not int:
                raise SkynetError(
                    f"run() timeout must be int, got {type_name(args[1])}"
                )
            if args[1] <= 0:
                return Result(False, "timeout must be positive")
            timeout = min(args[1], MAX_TIMEOUT)
        try:
            completed = subprocess.run(
                argv,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                errors="replace",
                timeout=timeout,
                env=child_env(),
                check=False,
            )
        except subprocess.TimeoutExpired:
            return Result(False, f"timed out after {timeout}s")
        except OSError as exc:
            return Result(False, exc.strerror or str(exc))
        stdout = completed.stdout or ""
        stderr = completed.stderr or ""
        truncated = (
            len(stdout) > MAX_OUTPUT_CHARS or len(stderr) > MAX_OUTPUT_CHARS
        )
        out = SkyMap()
        out.set("code", completed.returncode)
        out.set("stdout", stdout[:MAX_OUTPUT_CHARS])
        out.set("stderr", stderr[:MAX_OUTPUT_CHARS])
        out.set("truncated", truncated)
        return Result(True, out)

    define("run", sky_run)
    return module


def _argv(value: object) -> list[str]:
    if type(value) is not SkyList:
        raise SkynetError(f"run() argv must be a list, got {type_name(value)}")
    argv: list[str] = []
    for index, item in enumerate(value.items):
        if type(item) is not str:
            raise SkynetError(
                f"run() argv[{index}] must be str, got {type_name(item)}"
            )
        argv.append(item)
    return argv


def _timeout() -> int:
    raw = os.environ.get("SKYNET_PROC_TIMEOUT", str(DEFAULT_TIMEOUT))
    try:
        value = int(raw)
    except ValueError:
        return DEFAULT_TIMEOUT
    return max(1, min(value, MAX_TIMEOUT))
