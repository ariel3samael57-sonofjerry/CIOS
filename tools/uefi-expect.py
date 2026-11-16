#!/usr/bin/env python3
"""Run a command and succeed when ordered markers show up on its stdout."""
from __future__ import annotations

import argparse
import os
import signal
import subprocess
import sys
import time


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--timeout", type=float, default=180)
    ap.add_argument("--log", required=True)
    ap.add_argument("--need", action="append", default=[])
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    cmd = args.cmd
    if cmd[:1] == ["--"]:
        cmd = cmd[1:]
    if not cmd or not args.need:
        ap.error("pass --need and a command after --")

    log_dir = os.path.dirname(args.log)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
    err_path = args.log + ".qemu"
    buf = bytearray()
    need_i = 0
    pos = 0
    failed = ""

    with open(args.log, "wb") as out, open(err_path, "wb") as err:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=err,
            start_new_session=True,
        )
        assert proc.stdout is not None
        fd = proc.stdout.fileno()
        os.set_blocking(fd, False)
        deadline = time.monotonic() + args.timeout

        def text_from() -> str:
            return buf.decode("utf-8", "replace").replace("\r", "")

        def consume() -> None:
            nonlocal need_i, pos, failed
            text = text_from()
            if "*** CIOS KERNEL PANIC ***" in text or "\nBad magic\n" in text:
                failed = "kernel panic on serial"
                return
            while need_i < len(args.need):
                found = text.find(args.need[need_i], pos)
                if found < 0:
                    break
                pos = found + len(args.need[need_i])
                need_i += 1

        try:
            while need_i < len(args.need) and not failed and time.monotonic() < deadline:
                try:
                    chunk = os.read(fd, 4096)
                except BlockingIOError:
                    if proc.poll() is not None:
                        break
                    time.sleep(0.05)
                    continue
                if not chunk:
                    if proc.poll() is not None:
                        break
                    time.sleep(0.05)
                    continue
                buf += chunk
                out.write(chunk)
                out.flush()
                consume()
        finally:
            if proc.poll() is None:
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    proc.wait(timeout=5)
            while True:
                try:
                    chunk = os.read(fd, 4096)
                except BlockingIOError:
                    break
                if not chunk:
                    break
                buf += chunk
                out.write(chunk)
            out.flush()
            consume()
            proc.stdout.close()

    if failed:
        print(f"uefi-expect: {failed}", file=sys.stderr)
        return report(buf, err_path, args.log)
    if need_i < len(args.need):
        missing = args.need[need_i]
        print(f"uefi-expect: timed out waiting for {missing!r}", file=sys.stderr)
        return report(buf, err_path, args.log)
    print("uefi-expect: serial markers matched")
    return 0


def report(buf: bytearray, err_path: str, log: str) -> int:
    text = buf.decode("utf-8", "replace").replace("\r", "")
    print("--- serial (last lines) ---", file=sys.stderr)
    for line in text.splitlines()[-80:]:
        print(line, file=sys.stderr)
    if os.path.isfile(err_path) and os.path.getsize(err_path):
        print("--- qemu stderr ---", file=sys.stderr)
        with open(err_path, "r", errors="replace") as fh:
            err_lines = fh.read().splitlines()
        for line in err_lines[-40:]:
            print(line, file=sys.stderr)
    print(f"uefi-expect: full serial log is {log}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
