#!/usr/bin/env python3
"""Regression: concurrent Skynet gen phases must not cross-write model-reply.txt.

Root cause was a shared /queue/runs/current.meta file. The driver now prefers
the per-process CIOS_DEV_META path. This test hammers 7 concurrent invocations
plus a poison writer on a local current.meta and checks each out_path is isolated.
It never touches the live /root/cios/queue/runs/current.meta.
"""
from __future__ import annotations

import os
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

CIOS = Path(os.environ.get("CIOS", "/root/cios"))
SKYNET = CIOS / "bin" / "skynet"
JOB_SKY = CIOS / "skynet" / "jobs" / "cios_dev.sky"
SKY_PY = CIOS / "skynet" / ".venv" / "bin" / "python"


def _skynet_cmd() -> list[str]:
    if SKYNET.is_file() and os.access(SKYNET, os.X_OK):
        return [str(SKYNET)]
    if SKY_PY.is_file():
        return [str(SKY_PY), "-m", "skynet"]
    return [sys.executable, "-m", "skynet"]


STUB = r'''#!/usr/bin/env python3
import re, sys
data = sys.stdin.read()
m = re.search(r"MARKER=([A-Za-z0-9._-]+)", data)
sys.stdout.write("REPLY:" + (m.group(1) if m else "MISSING"))
sys.exit(0)
'''


def _write_meta(path: Path, out_path: Path, ctx_path: Path, prompt_path: Path, marker: str) -> None:
    ctx_path.write_text(f"Relevant source for the test.\nMARKER={marker}\n")
    text = (
        "phase=gen\n"
        "tier=tiny\n"
        "kind=code\n"
        f"title=Isolation test {marker}\n"
        "target=kernel/iso_test.c\n"
        "detail=Write a trivial comment only.\n"
        f"ctx_path={ctx_path}\n"
        f"prompt_path={prompt_path}\n"
        f"out_path={out_path}\n"
    )
    path.write_text(text)


def _run_skynet(env: dict, sky: Path, timeout: int = 60) -> subprocess.CompletedProcess:
    cmd = _skynet_cmd() + [str(sky)]
    return subprocess.run(cmd, text=True, capture_output=True, timeout=timeout, env=env)


class MetaIsolationTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(JOB_SKY.is_file(), f"missing {JOB_SKY}")
        self.td = tempfile.TemporaryDirectory(prefix="cios-meta-iso-")
        self.root = Path(self.td.name)
        self.runs = self.root / "runs"
        self.runs.mkdir()
        self.stub = self.root / "stub-llm"
        self.stub.write_text(STUB)
        self.stub.chmod(self.stub.stat().st_mode | stat.S_IEXEC)
        self.sky = JOB_SKY

    def tearDown(self):
        self.td.cleanup()

    def _base_env(self) -> dict:
        env = os.environ.copy()
        env["SKYNET_FS_WRITE_ROOT"] = str(self.runs)
        env["SKYNET_LLM_BIN"] = str(self.stub)
        env["SKYNET_LLM_TIMEOUT"] = "30"
        env.pop("CIOS_DEV_META", None)
        env["PYTHONPATH"] = str(CIOS / "skynet") + (
            (os.pathsep + env["PYTHONPATH"]) if env.get("PYTHONPATH") else ""
        )
        return env

    def test_getenv_path_isolated_under_concurrency(self):
        n = 7
        jobs = []
        for i in range(n):
            d = self.runs / f"job-{i}"
            d.mkdir()
            marker = f"job{i}tok"
            meta = d / "meta-gen.txt"
            out = d / "model-reply.txt"
            ctx = d / "context.txt"
            prompt = d / "prompt.txt"
            _write_meta(meta, out, ctx, prompt, marker)
            jobs.append((i, marker, meta, out))

        poison_dir = self.runs / "poison"
        poison_dir.mkdir()
        poison_out = poison_dir / "model-reply.txt"
        poison_ctx = poison_dir / "context.txt"
        poison_prompt = poison_dir / "prompt.txt"
        poison_meta = self.runs / "current.meta"
        _write_meta(poison_meta, poison_out, poison_ctx, poison_prompt, "POISON")
        stop = {"done": False}

        def poison_loop():
            while not stop["done"]:
                _write_meta(poison_meta, poison_out, poison_ctx, poison_prompt, "POISON")
                time.sleep(0.002)

        def one(job):
            i, marker, meta, out = job
            env = self._base_env()
            env["CIOS_DEV_META"] = str(meta)
            r = _run_skynet(env, self.sky)
            return i, marker, out, r

        with ThreadPoolExecutor(max_workers=n + 1) as pool:
            poison_f = pool.submit(poison_loop)
            futs = [pool.submit(one, j) for j in jobs]
            results = []
            for f in as_completed(futs):
                results.append(f.result())
            stop["done"] = True
            poison_f.result(timeout=10)

        failures = []
        for i, marker, out, r in sorted(results, key=lambda x: x[0]):
            if r.returncode != 0:
                failures.append(
                    f"job {i} rc={r.returncode} stdout={r.stdout!r} stderr={r.stderr[-800:]!r}"
                )
                continue
            if not out.is_file():
                failures.append(f"job {i} missing {out} stdout={r.stdout!r} stderr={r.stderr[-400:]!r}")
                continue
            text = out.read_text()
            if text != f"REPLY:{marker}":
                failures.append(f"job {i} expected REPLY:{marker}, got {text!r} log={r.stdout!r}")
        self.assertFalse(failures, "\n".join(failures))

        if poison_out.is_file():
            ptxt = poison_out.read_text()
            for i, marker, _out, _r in results:
                self.assertNotIn(
                    f"REPLY:{marker}",
                    ptxt,
                    f"poison out_path received job {i} reply (cross-talk)",
                )

    def test_backward_compat_current_meta_without_env(self):
        """Old callers that only write current.meta still work when env is unset.

        Uses a temp copy of cios_dev.sky whose default META path points at the
        temp current.meta, so the live queue file is never touched.
        """
        d = self.runs / "legacy"
        d.mkdir()
        marker = "legacytok"
        out = d / "model-reply.txt"
        ctx = d / "context.txt"
        prompt = d / "prompt.txt"
        meta = self.runs / "current.meta"
        _write_meta(meta, out, ctx, prompt, marker)

        src = JOB_SKY.read_text()
        self.assertIn('CIOS_DEV_META', src)
        default = "/home/ec2-user/cios/queue/runs/current.meta"
        self.assertIn(default, src)
        sky = self.root / "cios_dev_legacy.sky"
        sky.write_text(src.replace(default, str(meta)))

        env = self._base_env()
        self.assertNotIn("CIOS_DEV_META", env)
        r = _run_skynet(env, sky)
        self.assertEqual(r.returncode, 0, r.stdout + "\n" + r.stderr)
        self.assertTrue(out.is_file(), f"legacy out missing; stdout={r.stdout!r} stderr={r.stderr!r}")
        self.assertEqual(out.read_text(), f"REPLY:{marker}")
        self.assertIn("model reply written:", r.stdout)


if __name__ == "__main__":
    unittest.main()
