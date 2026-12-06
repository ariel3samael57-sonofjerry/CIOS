"""Tests for tools/kernel_memlint.py (job #817)."""

import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "kernel_memlint.py"
spec = importlib.util.spec_from_file_location("kernel_memlint", TOOL)
ml = importlib.util.module_from_spec(spec)
sys.modules["kernel_memlint"] = ml
spec.loader.exec_module(ml)

SAMPLE = r"""
#define BUF (64 * 1024)
#define SMALL 32
static char big_global[BUF];          /* file scope: fine */
int f(char *dst, const char *src, int n) {
    char ok[SMALL];
    char huge[BUF];
    static char st[BUF];              /* static local: fine */
    uint32_t words[2048];             /* 8192 bytes */
    char vla[n];
    strcpy(dst, src);
    // strcpy(dst, src); in a comment is ignored
    const char *s = "sprintf(x)";
    memcpy(dst, src, sizeof(dst));
    snprintf(ok, sizeof ok, "%s", src);
    return 0;
}
"""


def rules(findings):
    return sorted((f.line, f.rule) for f in findings)


def test_sample_findings():
    macros = ml.collect_macros([SAMPLE])
    assert macros["BUF"] == 65536 and macros["SMALL"] == 32
    got = rules(ml.lint_source("s.c", SAMPLE, macros))
    assert got == [(7, "MEM002"), (9, "MEM002"), (10, "MEM003"), (11, "MEM001"), (14, "MEM004")]


def test_threshold_and_clean_code():
    clean = "int g(void) { char b[16]; snprintf(b, sizeof b, \"x\"); return 0; }\n"
    assert ml.lint_source("c.c", clean, {}) == []
    tight = "void h(void) { char b[16]; }\n"
    assert rules(ml.lint_source("t.c", tight, {}, max_stack=8)) == [(1, "MEM002")]


def test_struct_fields_and_method_calls_not_flagged():
    src = "struct s { char name[100000]; };\nvoid u(int *pd, int i) { pd[i] = 0; root[i] |= 1; }\nvoid k(struct o *o) { o->strcpy(1); x.gets(2); }\n"
    assert ml.lint_source("s.c", src, {}) == []


def test_cli_exit_codes(tmp_path):
    (tmp_path / "a.h").write_text("#define N 8192\n")
    (tmp_path / "a.c").write_text("void f(void) { char t[N]; }\n")
    r = subprocess.run([sys.executable, str(TOOL), "--json", str(tmp_path)], check=False, capture_output=True, text=True)
    assert r.returncode == 1 and '"MEM002"' in r.stdout
    (tmp_path / "a.c").write_text("void f(void) { char t[16]; }\n")
    r = subprocess.run([sys.executable, str(TOOL), str(tmp_path)], check=False, capture_output=True, text=True)
    assert r.returncode == 0 and "0 finding(s)" in r.stdout
    r = subprocess.run([sys.executable, str(TOOL), str(tmp_path / "nope")], check=False, capture_output=True, text=True)
    assert r.returncode == 2


def test_real_kernel_flags_vfs_write_tmp():
    kernel = ROOT / "kernel"
    if not (kernel / "vfs.c").exists():
        return
    hits = [f for f in ml.lint_paths([str(kernel)]) if f.path.endswith("vfs.c") and f.rule == "MEM002"]
    assert any("tmp[VFS_MAX_SIZE]" in f.message for f in hits)
