import json, subprocess, pytest
from pathlib import Path


@pytest.fixture()
def repo(tmp_path, queue_mods, monkeypatch):
    w = queue_mods["worker"]
    work = tmp_path / "repo"; work.mkdir()
    run = tmp_path / "run"; run.mkdir()
    subprocess.run(["git", "init", "-q", str(work)], check=True)
    (work / "a.c").write_text("".join(f"line {i}\n" for i in range(1, 41)))
    subprocess.run(["git", "-C", str(work), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(work), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "i"], check=True)
    monkeypatch.setattr(w, "WORK", work)
    monkeypatch.setattr(w, "RUN", run)
    return w, work


def job(target="a.c"):
    return {"spec": json.dumps({"target": target}), "kind": "code", "id": 1}


def test_clean_diff_applies(repo):
    w, work = repo
    d = "--- a/a.c\n+++ b/a.c\n@@ -2,3 +2,3 @@\n line 2\n-line 3\n+LINE 3\n line 4\n"
    files, msg = w.h_patch(job(), d)
    assert files == ["a.c"] and "LINE 3" in (work / "a.c").read_text()


def test_bad_counts_and_fake_index_line(repo):
    w, work = repo
    d = "diff --git a/a.c b/a.c\nindex deadbee..cafef00 100644\n--- a/a.c\n+++ b/a.c\n@@ -2,9 +2,9 @@\n line 2\n-line 3\n+LINE 3\n line 4\n"
    files, _ = w.h_patch(job(), d)
    assert files == ["a.c"]


def test_offset_line_numbers_fuzzy(repo):
    w, work = repo
    d = "--- a/a.c\n+++ b/a.c\n@@ -30,3 +30,3 @@\n line 20\n-line 21\n+LINE 21\n line 22\n"
    files, _ = w.h_patch(job(), d)
    assert "LINE 21" in (work / "a.c").read_text()


def test_space_path_rejected(repo):
    w, work = repo
    d = "--- /dev/null\n+++ b/cios/skynet v0.1.1 web3 stdlib/hashing\n@@ -0,0 +1,2 @@\n+x\n+y\n"
    with pytest.raises(w.Junk):
        w.h_patch(job(), d)


def test_absolute_and_dotdot_paths(queue_mods):
    w = queue_mods["worker"]
    assert w.safe_relpath("/") is None
    assert w.safe_relpath("../etc/passwd") is None
    assert w.safe_relpath("a/x/../../y") is None
    assert w.safe_relpath("b/kernel/elf.c") == "kernel/elf.c"


def test_new_file_written(repo):
    w, work = repo
    d = "--- /dev/null\n+++ b/lib/new.py\n@@ -0,0 +1,3 @@\n+a = 1\n+b = 2\n+c = 3\n"
    files, _ = w.h_patch(job("lib/new.py"), d)
    assert (work / "lib/new.py").read_text() == "a = 1\nb = 2\nc = 3\n" and files == ["lib/new.py"]


def test_whole_file_replacement_small_file(repo):
    w, work = repo
    body = "".join(f"line {i}\n" for i in range(1, 41)).replace("line 7\n", "LINE 7\n")
    files, msg = w.h_patch(job(), "Here:\n```c\n" + body + "```\n")
    assert "whole-file" in msg and "LINE 7" in (work / "a.c").read_text()


def test_normalize_target(queue_mods):
    w = queue_mods["worker"]
    t = w.normalize_target({"target": "~/cios/skynet v0.1.1 web3 stdlib/bitcoin-read"})[0]["target"]
    assert t == "lang/skynet/skynet/web3/bitcoin_read.py"
    t = w.normalize_target({"target": "contrib/ai-lang (1.0 / repo v0.1.1; x)/rpc"})[0]["target"]
    assert t == "contrib/ai-lang/rpc"
    assert w.normalize_target({"target": "kernel/elf.c"})[0]["target"] == "kernel/elf.c"


def test_infra_failures_do_not_count(queue_mods):
    w = queue_mods["worker"]
    assert w.INFRA_FAIL.search("cios-model: all backends failed: groq: 429 backoff 7s")
    assert not w.INFRA_FAIL.search("fatal: pathspec did not match")
