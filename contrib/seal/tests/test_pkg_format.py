"""Job #2554: Seal.toml package formatter skeleton."""

import pathlib
import random
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import sealc
from seal_pkg_format import KEY_ORDER, format_manifest, main

CANON = (ROOT / "examples" / "pkg_app" / "Seal.toml").read_text(encoding="utf-8")


def parsed(tmp_path, text, name="Seal.toml"):
    d = tmp_path / "pkg"
    d.mkdir(exist_ok=True)
    p = d / name
    p.write_text(text, encoding="utf-8")
    return sealc.parse_seal_toml(p)


def test_example_is_already_canonical():
    assert format_manifest(CANON) == CANON


def test_reorders_requotes_and_keeps_meaning(tmp_path):
    messy = (
        "# my package\n\n"
        "deps = [ '../b' ,\"../a\" ]\n"
        "output='target/app'\n"
        "  name =   'app'  \n"
        "# the entry point\n"
        "entry = src/main.seal\n"
        "\n\n"
        "version = \"0.2.0\"\n"
        "custom = keep me\n"
    )
    out = format_manifest(messy)
    assert out == (
        "# my package\n\n"
        'name = "app"\n'
        'version = "0.2.0"\n'
        "# the entry point\n"
        'entry = "src/main.seal"\n'
        'deps = ["../b", "../a"]\n'
        'output = "target/app"\n\n'
        "custom = keep me\n"
    )
    assert parsed(tmp_path, out) == parsed(tmp_path, messy)


def test_duplicate_key_keeps_reader_value(tmp_path):
    text = 'name = "a"\nversion = "1.0.0"\nversion = "2.0.0"\n'
    out = format_manifest(text)
    assert out.count("version") == 1 and '"2.0.0"' in out
    assert parsed(tmp_path, out) == parsed(tmp_path, text)


def test_comment_above_first_key_stays_attached():
    text = "# about the version\nversion = '1'\nname = 'a'\n"
    out = format_manifest(text)
    assert out == 'name = "a"\n# about the version\nversion = "1"\n'
    assert format_manifest(out) == out


def test_defaults_stay_implicit_and_empty_input():
    assert format_manifest('version = "1.0.0"\n') == 'version = "1.0.0"\n'
    assert format_manifest("") == ""
    assert format_manifest("# only a comment\n") == "# only a comment\n"


def test_idempotent_and_semantics_on_random_manifests(tmp_path):
    rng = random.Random(1)
    words = ["../lib", "src/x.seal", "a", "pkg-1", "0.1.0"]
    for _ in range(200):
        lines = []
        for _k in range(rng.randint(0, 9)):
            r = rng.random()
            key = rng.choice(KEY_ORDER + ("extra", "flag"))
            q = rng.choice(['"', "'", ""])
            if r < 0.15:
                lines.append("# note " + rng.choice(words))
            elif r < 0.25:
                lines.append("")
            elif key in ("sources", "deps"):
                items = rng.sample(words, rng.randint(0, 3))
                lines.append(f"{key} = [" + ", ".join(f"{q}{w}{q}" for w in items) + "]")
            else:
                lines.append(f"{' ' * rng.randint(0, 2)}{key} = {q}{rng.choice(words)}{q}")
        text = "\n".join(lines) + ("\n" if lines else "")
        out = format_manifest(text)
        assert format_manifest(out) == out
        assert parsed(tmp_path, out) == parsed(tmp_path, text), text


def test_cli_check_and_write(tmp_path, capsys):
    d = tmp_path / "app"
    d.mkdir()
    (d / "Seal.toml").write_text("version='1'\nname=app\n", encoding="utf-8")
    assert main(["--check", str(d)]) == 1
    assert (d / "Seal.toml").read_text() == "version='1'\nname=app\n"  # check never writes
    assert main([str(d)]) == 0
    assert (d / "Seal.toml").read_text() == 'name = "app"\nversion = "1"\n'
    assert main(["--check", str(d)]) == 0
    assert main([str(tmp_path / "missing")]) == 2
    capsys.readouterr()


def test_sealc_pkg_fmt_subcommand(tmp_path):
    d = tmp_path / "app"
    d.mkdir()
    (d / "Seal.toml").write_text("deps=['../x']\nname=app\n", encoding="utf-8")
    run = [sys.executable, str(ROOT / "sealc.py"), "pkg", "fmt", "-C", str(d)]
    r = subprocess.run(run + ["--check"], capture_output=True, text=True, check=False)
    assert r.returncode == 1 and "needs formatting" in r.stdout
    r = subprocess.run(run, capture_output=True, text=True, check=False)
    assert r.returncode == 0, r.stderr
    assert (d / "Seal.toml").read_text() == 'name = "app"\ndeps = ["../x"]\n'
    r = subprocess.run(run + ["--check"], capture_output=True, text=True, check=False)
    assert r.returncode == 0 and "ok" in r.stdout
