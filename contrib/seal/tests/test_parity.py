"""E3: interpreter-vs-native parity runner over examples/ as a corpus.

Every .seal file under examples/ has an explicit verdict in CASES:

- parity: interpreter and native binary produce identical stdout
  (and both exit 0). Each backend runs in a fresh temp cwd so file
  I/O cannot leak between them; interpreter leak warnings
  ("sealc: warning: ...") are stripped before comparing, since they
  are diagnostics, not program output.
- skip: not parity-checked (nondeterministic, network, or
  long-running), but must still pass `sealc check`.
- native-unsupported: the interpreter runs it fine and the native
  backend refuses it with a clean SealError (E1 fail-loud policy).
- interp-fails-native-ok: the interpreter deliberately aborts
  (buffers.seal's intentional use-after-free) while native compiles
  and runs -- a documented semantic divergence, not a bug to fix here.
- interp-fails-native-unsupported: both backends refuse it, each in
  its own way (diag_stack.seal's intentional assert failure).
- native-only: the interpreter cannot run it (extern FFI) but the
  native backend can; the native output is asserted.
- library: no main(); must build as .o + .h via `sealc build`.
- project-entry: entry point of a Seal.toml project; covered by
  test_project_builds instead of standalone runs.

Adding a new example without a CASES entry fails
test_every_example_has_a_verdict -- triage it explicitly.

Run: ``python3 -m pytest contrib/seal/tests/test_parity.py``
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PY = sys.executable

# (relpath, verdict, argv, note)
CASES = [
    # ---- parity (33 files) ----
    ("examples/advanced.seal", "parity", [], ""),
    ("examples/apps/cli_tool.seal", "parity", [], "no args -> usage"),
    ("examples/apps/cli_tool.seal", "parity", ["hello"], "argv passes through"),
    ("examples/arrays.seal", "parity", [], ""),
    ("examples/collections33.seal", "parity", [], ""),
    ("examples/concurrency.seal", "parity", [], ""),
    ("examples/conditionals.seal", "parity", [], ""),
    ("examples/counter.seal", "parity", [], ""),
    ("examples/file_io.seal", "parity", [], ""),
    ("examples/functions.seal", "parity", [], ""),
    ("examples/hello.seal", "parity", [], ""),
    ("examples/hello_write.seal", "parity", [], ""),
    ("examples/io_result.seal", "parity", [], ""),
    ("examples/loop.seal", "parity", [], ""),
    ("examples/mod_pub.seal", "parity", [], "mod fns in the C backend"),
    ("examples/multifile.seal", "parity", [], ""),
    ("examples/native_collections.seal", "parity", [], ""),
    ("examples/native_collections15.seal", "parity", [], ""),
    ("examples/native_strings.seal", "parity", [], ""),
    ("examples/native_tcp.seal", "parity", [], "localhost TCP"),
    ("examples/native_try_io.seal", "parity", [], ""),
    ("examples/net_echo.seal", "parity", [], "localhost TCP + thread"),
    ("examples/os34.seal", "parity", [], ""),
    ("examples/pointers.seal", "parity", [], ""),
    ("examples/process_env.seal", "parity", [], ""),
    ("examples/result_discipline.seal", "parity", [], ""),
    ("examples/std_fs_demo.seal", "parity", [], ""),
    ("examples/stdlib24.seal", "parity", [], ""),
    ("examples/stdlib31.seal", "parity", [], ""),
    ("examples/regex.seal", "parity", [], ""),
    ("examples/structs.seal", "parity", [], ""),
    ("examples/systems.seal", "parity", [], ""),
    ("examples/systems50.seal", "parity", [], "memcpy element semantics"),
    ("examples/use_std.seal", "parity", [], ""),
    ("examples/use_std_path.seal", "parity", [], ""),
    # ---- skip (check only) ----
    ("examples/threads.seal", "skip", [], "thread print order is nondeterministic"),
    ("examples/http_native.seal", "skip", [], "needs network (example.com)"),
    ("examples/http_time.seal", "skip", [], "time_now/time_now_ms + network"),
    ("examples/apps/http_server.seal", "skip", [], "long-running server; never terminates"),
    # ---- native-unsupported (clean SealError, interp OK) ----
    ("examples/collections.seal", "native-unsupported", [], "for over map/set/vec var"),
    ("examples/features.seal", "native-unsupported", [], "enum value"),
    ("examples/forloop.seal", "native-unsupported", [], "for over named array + len()"),
    ("examples/match_result.seal", "native-unsupported", [], "enum construction"),
    ("examples/mem_leak.seal", "native-unsupported", [], "mem_stats() is interp-only"),
    ("examples/mem_track.seal", "native-unsupported", [], "mem_track() is interp-only"),
    ("examples/slices.seal", "native-unsupported", [], "slice() is interp-only"),
    ("examples/strings.seal", "native-unsupported", [], "str_split() is interp-only"),
    # ---- interpreter fails by design ----
    ("examples/buffers.seal", "interp-fails-native-ok", [],
     "intentional use-after-free: interp aborts, native prints 0"),
    ("examples/diag_stack.seal", "interp-fails-native-unsupported", [],
     "intentional assert failure for the call-stack demo"),
    # ---- native-only ----
    ("examples/hello_syscall.seal", "native-only", [],
     "extern write(): the interpreter cannot call externs"),
    # ---- libraries (no main) ----
    ("examples/libadd.seal", "library", [], ""),
    ("examples/libutil.seal", "library", [], ""),
    ("examples/pkg_lib/src/lib.seal", "library", [], ""),
    ("examples/pkg_priv/src/helper.seal", "library", [], ""),
    ("examples/project/src/util.seal", "library", [], ""),
    # ---- project entries (see test_project_builds) ----
    ("examples/pkg_app/src/main.seal", "project-entry", [], ""),
    ("examples/pkg_priv/src/main.seal", "project-entry", [], ""),
    ("examples/project/src/main.seal", "project-entry", [], ""),
]


def run(cmd, cwd, timeout):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd)
    return r.returncode, r.stdout, r.stderr


def normalize(out):
    lines = [ln for ln in out.splitlines() if not ln.startswith("sealc: warning:")]
    return "\n".join(lines) + ("\n" if lines else "")


def assert_clean_seal_error(testcase, rc, stderr):
    testcase.assertEqual(rc, 1, stderr)
    testcase.assertIn("sealc: error:", stderr)
    testcase.assertNotIn("Traceback", stderr)


class Parity(unittest.TestCase):
    def test_every_example_has_a_verdict(self):
        files = {str(p.relative_to(ROOT)) for p in ROOT.glob("examples/**/*.seal")}
        covered = {rel for rel, _v, _a, _n in CASES}
        missing = sorted(files - covered)
        self.assertEqual(missing, [], f"examples without a parity verdict: {missing}")
        extra = sorted(covered - files)
        self.assertEqual(extra, [], f"verdicts for missing files: {extra}")

    def test_corpus(self):
        for rel, verdict, argv, note in CASES:
            with self.subTest(file=rel, verdict=verdict, argv=argv):
                getattr(self, f"_check_{verdict.replace('-', '_')}")(
                    ROOT / rel, argv, note)

    def _check_parity(self, path, argv, _note):
        with tempfile.TemporaryDirectory(prefix="seal_par_") as td:
            td = pathlib.Path(td)
            irc, iout, ierr = run(
                [PY, str(ROOT / "sealc.py"), "run", str(path), *argv], td, 25)
            self.assertEqual(irc, 0, f"interpreter failed:\n{ierr}")
            crc, _cout, cerr = run(
                [PY, str(ROOT / "sealc.py"), "compile", str(path), "-o", str(td / "prog")],
                td, 120)
            self.assertEqual(crc, 0, f"native compile failed:\n{cerr}")
            nrc, nout, nerr = run([str(td / "prog"), *argv], td, 25)
            self.assertEqual(nrc, 0, f"native run failed:\n{nerr}")
            self.assertEqual(normalize(iout), nout,
                             f"interp vs native output differ for {path}")

    def _check_skip(self, path, _argv, _note):
        rc, _out, err = run([PY, str(ROOT / "sealc.py"), "check", str(path)],
                            ROOT, 60)
        self.assertEqual(rc, 0, err)

    def _check_native_unsupported(self, path, _argv, _note):
        with tempfile.TemporaryDirectory(prefix="seal_par_") as td:
            irc, _iout, ierr = run(
                [PY, str(ROOT / "sealc.py"), "run", str(path)], td, 25)
            self.assertEqual(irc, 0, f"interpreter should run it:\n{ierr}")
            crc, _cout, cerr = run(
                [PY, str(ROOT / "sealc.py"), "compile", str(path), "-o",
                 str(pathlib.Path(td) / "prog")], td, 120)
            assert_clean_seal_error(self, crc, cerr)

    def _check_interp_fails_native_ok(self, path, _argv, _note):
        with tempfile.TemporaryDirectory(prefix="seal_par_") as td:
            td = pathlib.Path(td)
            irc, _iout, ierr = run(
                [PY, str(ROOT / "sealc.py"), "run", str(path)], td, 25)
            self.assertEqual(irc, 1, "interpreter should abort by design")
            self.assertIn("sealc:", ierr)
            self.assertNotIn("Traceback", ierr)
            crc, _cout, cerr = run(
                [PY, str(ROOT / "sealc.py"), "compile", str(path), "-o",
                 str(td / "prog")], td, 120)
            self.assertEqual(crc, 0, f"native should compile it:\n{cerr}")

    def _check_interp_fails_native_unsupported(self, path, _argv, _note):
        with tempfile.TemporaryDirectory(prefix="seal_par_") as td:
            irc, _iout, ierr = run(
                [PY, str(ROOT / "sealc.py"), "run", str(path)], td, 25)
            self.assertEqual(irc, 1, "interpreter should abort by design")
            self.assertIn("sealc:", ierr)
            self.assertNotIn("Traceback", ierr)
            crc, _cout, cerr = run(
                [PY, str(ROOT / "sealc.py"), "compile", str(path), "-o",
                 str(pathlib.Path(td) / "prog")], td, 120)
            assert_clean_seal_error(self, crc, cerr)

    def _check_native_only(self, path, _argv, _note):
        with tempfile.TemporaryDirectory(prefix="seal_par_") as td:
            td = pathlib.Path(td)
            irc, _iout, ierr = run(
                [PY, str(ROOT / "sealc.py"), "run", str(path)], td, 25)
            self.assertEqual(irc, 1, "interpreter cannot call externs")
            self.assertIn("unknown function", ierr)
            crc, _cout, cerr = run(
                [PY, str(ROOT / "sealc.py"), "compile", str(path), "-o",
                 str(td / "prog")], td, 120)
            self.assertEqual(crc, 0, f"native should compile it:\n{cerr}")
            nrc, nout, nerr = run([str(td / "prog")], td, 25)
            self.assertEqual(nrc, 0, nerr)
            self.assertEqual(nout, "hello from SEAL via write()\n")

    def _check_library(self, path, _argv, _note):
        with tempfile.TemporaryDirectory(prefix="seal_par_") as td:
            outdir = pathlib.Path(td) / "out"
            rc, _out, err = run(
                [PY, str(ROOT / "sealc.py"), "build", str(path), "-o", str(outdir)],
                td, 120)
            self.assertEqual(rc, 0, err)
            self.assertTrue((outdir / f"{path.stem}.o").is_file())
            self.assertTrue((outdir / f"{path.stem}.h").is_file())

    def _check_project_entry(self, _path, _argv, _note):
        # Covered by test_project_builds below.
        pass


class Projects(unittest.TestCase):
    def test_project_builds(self):
        cases = [
            (["examples/project"], "examples/project", "42\n"),
            (["examples/pkg_app", "examples/pkg_lib"], "examples/pkg_app", "42\n6\n"),
            (["examples/pkg_priv"], "examples/pkg_priv", "2\n"),
        ]
        for dirs, target, expected in cases:
            with self.subTest(project=target):
                with tempfile.TemporaryDirectory(prefix="seal_proj_") as td:
                    td = pathlib.Path(td)
                    for d in dirs:
                        shutil.copytree(ROOT / d, td / pathlib.Path(d).name)
                    proj = td / pathlib.Path(target).name
                    rc, _out, err = run(
                        [PY, str(ROOT / "sealc.py"), "project", "build", "-C", str(proj)],
                        td, 120)
                    self.assertEqual(rc, 0, err)
                    binary = proj / "target" / proj.name
                    if not binary.is_file():
                        # output from Seal.toml
                        outs = list((proj / "target").glob("*"))
                        self.assertEqual(len(outs), 1, str(outs))
                        binary = outs[0]
                    nrc, nout, nerr = run([str(binary)], td, 25)
                    self.assertEqual(nrc, 0, nerr)
                    self.assertEqual(nout, expected)


if __name__ == "__main__":
    unittest.main()
