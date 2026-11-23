#!/usr/bin/env python3
"""SEAL 3.5.0 — 3.5 tip: Phase H maturity freeze.

Command-line interface (thin driver). The compiler itself lives in
ast_nodes.py (AST + errors + version), lexer.py, parser.py,
interp.py (checker + interpreter), and cgen.py (C backend).
This module keeps the driver — project loading, REPL, formatter,
test runner, and main() — and re-exports the public compiler API
so existing `import sealc; sealc.Lexer` users keep working.
"""
from __future__ import annotations

import argparse
import pathlib
import sys

from ast_nodes import (
    SEAL_VERSION,
    VERSION,
    SealError,
    ArrayLit,
    Assign,
    Binary,
    Break,
    Call,
    Continue,
    EnumDef,
    EnumLit,
    Expr,
    ExprStmt,
    ExternFn,
    Field,
    FieldAssign,
    FieldDecl,
    FnDecl,
    For,
    FuncRef,
    Function,
    If,
    Index,
    IndexAssign,
    Let,
    Literal,
    Match,
    MatchArm,
    MethodCall,
    ModuleAccess,
    ModuleDef,
    Name,
    Param,
    Print,
    Program,
    Range,
    Return,
    Stmt,
    StructDef,
    StructLit,
    TupleLit,
    Unary,
    Unsafe,
    UseDecl,
    While,
)
from cgen import (
    C_TYPE,
    CGenerator,
    INTERP_ONLY_BUILTINS,
    compile_to_native,
    find_c_compiler,
    generate_c,
    generate_header,
)
from interp import (
    BreakSignal,
    ContinueSignal,
    FuncRefValue,
    Interpreter,
    ReturnSignal,
    check_program,
    type_of_value,
)
from lexer import Lexer, Token
from parser import Parser

__all__ = [
    "SEAL_VERSION", "VERSION", "SealError",
    "ArrayLit",
    "Assign",
    "Binary",
    "Break",
    "Call",
    "Continue",
    "EnumDef",
    "EnumLit",
    "Expr",
    "ExprStmt",
    "ExternFn",
    "Field",
    "FieldAssign",
    "FieldDecl",
    "FnDecl",
    "For",
    "FuncRef",
    "Function",
    "If",
    "Index",
    "IndexAssign",
    "Let",
    "Literal",
    "Match",
    "MatchArm",
    "MethodCall",
    "ModuleAccess",
    "ModuleDef",
    "Name",
    "Param",
    "Print",
    "Program",
    "Range",
    "Return",
    "Stmt",
    "StructDef",
    "StructLit",
    "TupleLit",
    "Unary",
    "Unsafe",
    "UseDecl",
    "While",
    "C_TYPE", "CGenerator", "INTERP_ONLY_BUILTINS",
    "compile_to_native", "find_c_compiler", "generate_c", "generate_header",
    "BreakSignal", "ContinueSignal", "FuncRefValue", "Interpreter",
    "ReturnSignal", "check_program", "type_of_value",
    "Lexer", "Token", "Parser",
    "load_source", "merge_programs", "resolve_use_path", "run_repl",
    "format_seal_source", "format_seal_file", "project_init", "run_tests",
    "load_and_resolve", "parse_seal_toml", "load_project", "build_project",
    "main",
]


def load_source(path: pathlib.Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as e:
        raise SealError(f"cannot read {path}: {e}")

def merge_programs(base: Program, extra: Program) -> Program:
    return Program(
        structs=base.structs + extra.structs,
        enums=base.enums + extra.enums,
        modules=base.modules + extra.modules,
        functions=base.functions + extra.functions,
        externs=base.externs + extra.externs,
        uses=base.uses + extra.uses,
    )

def _use_search_dirs(from_file: pathlib.Path) -> list[pathlib.Path]:
    """Directories searched for `use \"...\"` paths."""
    dirs = [from_file.parent.resolve()]
    # SEAL_PATH like PATH
    import os as _os
    for part in (_os.environ.get("SEAL_PATH") or "").split(_os.pathsep):
        if part:
            dirs.append(pathlib.Path(part).resolve())
    # compiler-adjacent std/
    here = pathlib.Path(__file__).resolve().parent
    dirs.append(here / "std")
    dirs.append(here)
    # dedupe preserving order
    out, seen = [], set()
    for d in dirs:
        s = str(d)
        if s not in seen:
            seen.add(s)
            out.append(d)
    return out

def resolve_use_path(from_file: pathlib.Path, use_path: str) -> pathlib.Path:
    # std::ffi → std/ffi.seal ; std::fs → std/fs.seal or std/fs/mod.seal
    norm = use_path.replace("::", "/")
    cands = [use_path, norm]
    for c in list(cands):
        if not c.endswith(".seal"):
            cands.append(c + ".seal")
            cands.append(c + "/mod.seal")
    if pathlib.Path(use_path).is_absolute() and pathlib.Path(use_path).exists():
        return pathlib.Path(use_path)
    for d in _use_search_dirs(from_file):
        for c in cands:
            cand = (d / c).resolve()
            if cand.is_file():
                return cand
            if cand.is_dir():
                mod = cand / "mod.seal"
                if mod.is_file():
                    return mod.resolve()
            cand2 = (d / "std" / pathlib.Path(c).name).resolve()
            if cand2.is_file():
                return cand2
    raise SealError(f"cannot resolve use \"{use_path}\" (searched SEAL_PATH and std/)")

def run_repl() -> int:
    """Interactive REPL. Supports expressions, statements, and fn/struct/enum decls."""
    print(VERSION)
    print("Type :quit or :exit to leave. Prefix expressions are printed automatically.")
    buffer: list[str] = []
    preamble = "fn __repl_boot() -> Unit { }\n"  # keep parser happy until user defines main
    stored_decls = ""

    def try_run(src: str) -> None:
        nonlocal stored_decls
        full = stored_decls + "\n" + src
        # Ensure there is a main
        if "fn main" not in full:
            # wrap statements in main
            if src.strip().startswith(("fn ", "struct ", "enum ", "mod ", "use ", "extern ", "pub ", "export ")):
                stored_decls = full
                # declare empty main for check
                prog_src = full + "\nfn main() -> Unit { }\n"
            else:
                body = src if src.rstrip().endswith(";") or src.strip().endswith("}") else src + ";"
                # auto-print bare expressions (no trailing assignment keyword)
                stripped = body.strip().rstrip(";")
                if stripped and not any(stripped.startswith(k) for k in (
                    "let ", "print", "return", "if ", "while ", "for ", "match ", "break", "continue", "unsafe"
                )):
                    body = f"print({stripped});"
                prog_src = stored_decls + f"\nfn main() -> Unit {{\n{body}\n}}\n"
        else:
            prog_src = full
        program = Parser(Lexer(prog_src).tokenize()).parse()
        check_program(program)
        Interpreter(program).run()
        if src.strip().startswith(("fn ", "struct ", "enum ", "mod ", "use ", "extern ", "pub ", "export ")):
            stored_decls = stored_decls + "\n" + src

    while True:
        try:
            line = input("seal> " if not buffer else "...   ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not buffer and line.strip() in (":quit", ":exit", "quit", "exit"):
            return 0
        if not buffer and line.strip() in (":help", "help"):
            print("Commands: :quit, :help")
            print("Enter SEAL code. Declarations persist. Expressions are printed.")
            continue
        buffer.append(line)
        text = "\n".join(buffer)
        # continue if braces unbalanced
        if text.count("{") > text.count("}"):
            continue
        buffer = []
        if not text.strip():
            continue
        try:
            try_run(text)
        except SealError as e:
            print(f"{e}")
        except Exception as e:
            print(f"{e}")
    return 0

def format_seal_source(src: str) -> str:
    """Lightweight formatter: normalize indentation and spacing around braces/semicolons."""
    lines = src.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    indent = 0
    for raw in lines:
        line = raw.strip()
        if not line:
            out.append("")
            continue
        # decrease before closing braces
        closes = 0
        i = 0
        while i < len(line) and line[i] == "}":
            closes += 1
            i += 1
        indent = max(0, indent - closes)
        # simple spacing: " )" -> ")", "( " -> "("
        spaced = line
        for a, b in [("( ", "("), (" )", ")"), (" ,", ","), (",  ", ", "), ("  ", " ")]:
            while a in spaced:
                spaced = spaced.replace(a, b)
        out.append(("    " * indent) + spaced)
        # increase after lines ending with {
        if spaced.endswith("{"):
            indent += 1
        # account for } only lines already handled; trailing } on same line
        if spaced.endswith("}") and not spaced.startswith("}"):
            # e.g. } else {
            pass
        elif "}" in spaced and not spaced.startswith("}"):
            # mid-line closes already counted poorly; keep simple
            pass
    text = "\n".join(out)
    if not text.endswith("\n"):
        text += "\n"
    return text


def format_seal_file(path: pathlib.Path, write: bool = True) -> str:
    src = path.read_text(encoding="utf-8")
    formatted = format_seal_source(src)
    if write and formatted != src:
        path.write_text(formatted, encoding="utf-8")
    return formatted


def project_init(root: pathlib.Path, name: str | None = None) -> pathlib.Path:
    """Create a minimal Seal.toml + src/main.seal project."""
    root = root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    proj = name or root.name or "app"
    toml = root / "Seal.toml"
    src = root / "src"
    src.mkdir(exist_ok=True)
    main = src / "main.seal"
    if not toml.exists():
        toml.write_text(
            f'''# SEAL project
name = "{proj}"
version = "0.1.0"
entry = "src/main.seal"
sources = []
deps = []
output = "target/{proj}"
''',
            encoding="utf-8",
        )
    if not main.exists():
        main.write_text(
            '''fn main() -> Unit {
    print("hello from SEAL project");
}
''',
            encoding="utf-8",
        )
    (root / "target").mkdir(exist_ok=True)
    return toml


def run_tests(paths: list[str] | None) -> int:
    """Run .seal test files. Default: tests/ under cwd or next to sealc."""
    roots: list[pathlib.Path] = []
    if paths:
        for p in paths:
            roots.append(pathlib.Path(p))
    else:
        for cand in (pathlib.Path("tests"), pathlib.Path(__file__).resolve().parent / "tests"):
            if cand.is_dir():
                roots.append(cand)
                break
        if not roots:
            print("sealc test: no tests/ directory found")
            return 1
    files: list[pathlib.Path] = []
    for r in roots:
        if r.is_file() and r.suffix == ".seal":
            files.append(r)
        elif r.is_dir():
            files.extend(sorted(r.glob("test_*.seal")))
            files.extend(sorted(r.glob("*_test.seal")))
            if not files:
                files.extend(sorted(r.glob("*.seal")))
    # dedupe
    seen = set()
    uniq = []
    for f in files:
        k = str(f.resolve())
        if k not in seen:
            seen.add(k)
            uniq.append(f)
    files = uniq
    if not files:
        print("sealc test: no test files found")
        return 1
    passed = failed = 0
    for f in files:
        name = str(f)
        try:
            program = load_and_resolve(f)
            check_program(program)
            Interpreter(program, str(f)).run()
            print(f"ok   {name}")
            passed += 1
        except Exception as e:
            print(f"FAIL {name}: {e}")
            failed += 1
    total = passed + failed
    print("---")
    print(f"test summary: {passed} passed, {failed} failed, {total} total")
    if failed:
        print("result: FAIL")
        return 1
    print("result: OK")
    return 0

def load_and_resolve(path: pathlib.Path, seen: set[str] | None = None) -> Program:
    """Parse a file and recursively resolve `use \"other.seal\";` with search paths."""
    seen = seen or set()
    key = str(path.resolve())
    if key in seen:
        return Program([], [], [], [], [], [])
    seen.add(key)
    src = load_source(path)
    program = Parser(Lexer(src).tokenize()).parse()
    origin = str(path.resolve())
    for f in program.functions:
        f.origin = origin
    for m in program.modules:
        for mf in m.functions:
            mf.origin = origin
    for u in list(program.uses):
        other = resolve_use_path(path, u.path)
        child = load_and_resolve(other, seen)
        program = merge_programs(program, child)
    return program

def parse_seal_toml(path: pathlib.Path) -> dict:
    """Minimal TOML-ish parser for Seal.toml (key = value strings/bools)."""
    data: dict = {
        "name": path.parent.name,
        "version": "0.0.0",
        "entry": "main.seal",
        "sources": [],
        "deps": [],
        "output": None,
    }
    text = path.read_text(encoding="utf-8")
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key in ("sources", "deps"):
            val = val.strip("[]")
            parts = [x.strip().strip('"').strip("'") for x in val.split(",") if x.strip()]
            data[key] = parts
        elif key in data or key in ("name", "version", "entry", "output"):
            data[key] = val
    return data


def load_project(root: pathlib.Path) -> tuple[Program, dict]:
    """Load Seal.toml project: entry + sources + recursive use."""
    toml = root / "Seal.toml"
    if not toml.is_file():
        raise SealError(f"no Seal.toml in {root}")
    cfg = parse_seal_toml(toml)
    entry = root / cfg["entry"]
    if not entry.is_file():
        raise SealError(f"entry not found: {entry}")
    program = load_and_resolve(entry)
    # path dependencies (local packages or .seal files)
    for rel in cfg.get("deps") or []:
        dep = (root / rel).resolve()
        if dep.is_dir():
            dep_toml = dep / "Seal.toml"
            if dep_toml.is_file():
                dep_prog, dep_cfg = load_project(dep)
                program = merge_programs(program, dep_prog)
            else:
                for f in sorted(dep.rglob("*.seal")):
                    program = merge_programs(program, load_and_resolve(f))
        elif dep.is_file():
            program = merge_programs(program, load_and_resolve(dep))
        else:
            raise SealError(f"dep not found: {dep}")
    for rel in cfg.get("sources") or []:
        sp = root / rel
        if sp.is_dir():
            for f in sorted(sp.rglob("*.seal")):
                if f.resolve() == entry.resolve():
                    continue
                program = merge_programs(program, load_and_resolve(f))
        elif sp.is_file():
            if sp.resolve() != entry.resolve():
                program = merge_programs(program, load_and_resolve(sp))
        else:
            raise SealError(f"source not found: {sp}")
    return program, cfg


def build_project(root: pathlib.Path, out: pathlib.Path | None = None) -> pathlib.Path:
    program, cfg = load_project(root)
    check_program(program)
    name = cfg.get("name") or root.name
    if out is None:
        if cfg.get("output"):
            out = root / cfg["output"]
        else:
            out = root / "target" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    compile_to_native(program, out)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sealc", description=f"SEAL {SEAL_VERSION} systems compiler/interpreter")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("version")
    for cmd in ("run", "check", "tokens"):
        p = sub.add_parser(cmd)
        p.add_argument("file")
        if cmd != "tokens":
            p.add_argument("extra", nargs="*", help="additional .seal files to merge")
            if cmd == "run":
                p.add_argument("--trace", action="store_true", help="print call trace")
    p_compile = sub.add_parser("compile", help="transpile SEAL to C and produce a native executable")
    p_compile.add_argument("file")
    p_compile.add_argument("extra", nargs="*", help="additional .seal files or .c/.o to link")
    p_compile.add_argument("--target", default="native", help="native, linux, windows, macos")
    p_compile.add_argument("--release", action="store_true", help="optimize for speed (-O3 -DNDEBUG)")
    p_compile.add_argument("-o", "--output", help="output binary path")
    p_compile.add_argument("--emit-c", help="write generated C source")
    p_compile.add_argument("--emit-obj", action="store_true", help="emit a linkable .o instead of an executable")
    p_compile.add_argument("--keep-c", action="store_true")
    p_compile.add_argument("-l", "--link", action="append", default=[], help="extra linker libs, e.g. -lm")
    p_build = sub.add_parser("build", help="build linkable .o + C header for export fns")
    p_build.add_argument("file")
    p_build.add_argument("extra", nargs="*", help="additional .seal files")
    p_build.add_argument("-o", "--output", required=True, help="output directory or base path")
    sub.add_parser("repl", help="interactive SEAL read-eval-print loop")
    p_lsp = sub.add_parser("lsp", help="basic language server (diagnostics over stdin)")
    p_debug = sub.add_parser("debug", help="run with call trace")
    p_debug.add_argument("file")
    p_lsp.add_argument("--stdio", action="store_true", help="run over stdio (default)")
    p_test = sub.add_parser("test", help="run SEAL tests (tests/*.seal or given paths)")
    p_test.add_argument("paths", nargs="*", help="test files or directories (default: tests/)")
    p_fmt = sub.add_parser("fmt", help="format .seal sources (basic indent/spacing)")
    p_fmt.add_argument("paths", nargs="+", help="files or directories to format")
    p_fmt.add_argument("--check", action="store_true", help="exit 1 if any file would change")
    p_pkg = sub.add_parser("pkg", help="package manager (local path deps + lockfile)")
    p_pkg_sub = p_pkg.add_subparsers(dest="pkg_cmd")
    p_pkg_init = p_pkg_sub.add_parser("init", help="initialize package")
    p_pkg_init.add_argument("-C", "--directory", default=".")
    p_pkg_init.add_argument("--name")
    p_pkg_add = p_pkg_sub.add_parser("add", help="add a path dependency")
    p_pkg_add.add_argument("path")
    p_pkg_add.add_argument("-C", "--directory", default=".")
    p_pkg_lock = p_pkg_sub.add_parser("lock", help="write Seal.lock")
    p_pkg_lock.add_argument("-C", "--directory", default=".")
    p_pkg_status = p_pkg_sub.add_parser("status", help="show deps and lock")
    p_pkg_status.add_argument("-C", "--directory", default=".")
    p_proj = sub.add_parser("project", help="Seal.toml project tools")
    p_proj_sub = p_proj.add_subparsers(dest="project_cmd")
    p_proj_build = p_proj_sub.add_parser("build", help="compile project entry + sources to native binary")
    p_proj_build.add_argument("-C", "--directory", default=".", help="project root (default: .)")
    p_proj_build.add_argument("-o", "--output", help="output binary path")
    p_proj_check = p_proj_sub.add_parser("check", help="typecheck project")
    p_proj_check.add_argument("-C", "--directory", default=".", help="project root (default: .)")
    p_proj_init = p_proj_sub.add_parser("init", help="create Seal.toml + src/main.seal")
    p_proj_init.add_argument("-C", "--directory", default=".", help="project root (default: .)")
    p_proj_init.add_argument("--name", help="project name (default: directory name)")
    p_proj_ver = p_proj_sub.add_parser("version", help="print package name and version from Seal.toml")
    p_proj_ver.add_argument("-C", "--directory", default=".", help="project root (default: .)")
    args = ap.parse_args(argv)
    try:
        if args.command == "version":
            print(VERSION)
            return 0
        if args.command == "lsp":
            # Improved LSP 2.6: basic initialize + publishDiagnostics for a file if given
            import json, os
            print("SEAL LSP 2.6 ready (stdio).", file=sys.stderr)
            # Simple loop for a few messages
            for _ in range(5):
                line = sys.stdin.readline()
                if not line:
                    break
                if line.startswith("Content-Length:"):
                    length = int(line.split(":")[1].strip())
                    sys.stdin.readline()  # blank
                    body = sys.stdin.read(length)
                    try:
                        msg = json.loads(body)
                        if msg.get("method") == "initialize":
                            resp = {"jsonrpc":"2.0","id":msg.get("id"),"result":{"capabilities":{"textDocumentSync":1,"diagnosticProvider":{"interFileDependencies":False,"workspaceDiagnostics":False}}}}
                            out = json.dumps(resp)
                            sys.stdout.write(f"Content-Length: {len(out)}\r\n\r\n{out}")
                            sys.stdout.flush()
                        elif msg.get("method") == "textDocument/didOpen":
                            uri = msg.get("params",{}).get("textDocument",{}).get("uri","")
                            path = uri.replace("file://","") if uri.startswith("file://") else None
                            diags = []
                            if path and pathlib.Path(path).is_file():
                                try:
                                    prog = load_and_resolve(pathlib.Path(path))
                                    check_program(prog)
                                except SealError as e:
                                    diags.append({"range":{"start":{"line":0,"character":0},"end":{"line":0,"character":1}},"message":str(e),"severity":1})
                            notif = {"jsonrpc":"2.0","method":"textDocument/publishDiagnostics","params":{"uri":uri,"diagnostics":diags}}
                            out = json.dumps(notif)
                            sys.stdout.write(f"Content-Length: {len(out)}\r\n\r\n{out}")
                            sys.stdout.flush()
                    except Exception as ex:
                        print(f"lsp error: {ex}", file=sys.stderr)
            return 0
        if args.command == "repl":
            return run_repl()
        if args.command == "test":
            return run_tests(args.paths)
        if args.command == "fmt":
            paths: list[pathlib.Path] = []
            for raw in args.paths:
                pth = pathlib.Path(raw)
                if pth.is_dir():
                    paths.extend(sorted(pth.rglob("*.seal")))
                else:
                    paths.append(pth)
            changed = 0
            for fp in paths:
                if not fp.is_file():
                    print(f"skip {fp}: not a file", file=sys.stderr)
                    continue
                original = fp.read_text(encoding="utf-8")
                formatted = format_seal_source(original)
                if formatted != original:
                    changed += 1
                    if args.check:
                        print(f"would format {fp}")
                    else:
                        fp.write_text(formatted, encoding="utf-8")
                        print(f"formatted {fp}")
                else:
                    print(f"ok {fp}")
            if args.check and changed:
                print(f"fmt check: {changed} file(s) need formatting")
                return 1
            print(f"fmt: {len(paths)} file(s), {changed} changed")
            return 0
        if args.command == "pkg":
            root = pathlib.Path(getattr(args, "directory", ".")).resolve()
            toml_path = root / "Seal.toml"
            if args.pkg_cmd == "init":
                project_init(root, getattr(args, "name", None))
                print(f"OK: package initialized in {root}")
                return 0
            if not toml_path.is_file():
                raise SealError(f"no Seal.toml in {root}")
            cfg = parse_seal_toml(toml_path)
            if args.pkg_cmd == "add":
                dep = args.path
                deps = list(cfg.get("deps") or [])
                if dep not in deps:
                    deps.append(dep)
                # rewrite toml simply
                lines = toml_path.read_text().splitlines()
                out = []
                found = False
                for line in lines:
                    if line.strip().startswith("deps"):
                        out.append(f'deps = [{", ".join(repr(d) for d in deps)}]')
                        found = True
                    else:
                        out.append(line)
                if not found:
                    out.append(f'deps = [{", ".join(repr(d) for d in deps)}]')
                toml_path.write_text("\n".join(out) + "\n")
                print(f"OK: added dep {dep}")
                return 0
            if args.pkg_cmd == "lock":
                lock = {"name": cfg.get("name"), "version": cfg.get("version", "0.0.0"), "deps": cfg.get("deps") or []}
                import json
                (root / "Seal.lock").write_text(json.dumps(lock, indent=2) + "\n")
                print(f"OK: wrote {root / 'Seal.lock'}")
                return 0
            if args.pkg_cmd == "status":
                print(f"{cfg.get('name')} {cfg.get('version', '0.0.0')}")
                print("deps:", cfg.get("deps") or [])
                lockp = root / "Seal.lock"
                if lockp.is_file():
                    print("lock:", lockp.read_text().strip())
                else:
                    print("lock: (none)")
                return 0
            print("sealc pkg: use init, add, lock, or status", file=sys.stderr)
            return 1
        if args.command == "project":
            root = pathlib.Path(getattr(args, "directory", ".")).resolve()
            if args.project_cmd == "init":
                toml = project_init(root, getattr(args, "name", None))
                print(f"OK: project initialized -> {toml}")
                return 0
            if args.project_cmd == "version":
                toml = root / "Seal.toml"
                if not toml.is_file():
                    raise SealError(f"no Seal.toml in {root}")
                cfg = parse_seal_toml(toml)
                print(f"{cfg.get('name', root.name)} {cfg.get('version', '0.0.0')}")
                return 0
            if args.project_cmd == "check":
                program, cfg = load_project(root)
                check_program(program)
                print(f"OK: project {cfg.get('name', root.name)} checked")
                return 0
            if args.project_cmd == "build":
                out = pathlib.Path(args.output) if getattr(args, "output", None) else None
                built = build_project(root, out)
                print(f"OK: project built -> {built}")
                return 0
            print("sealc project: use 'init', 'build', or 'check'", file=sys.stderr)
            return 1
        path = pathlib.Path(args.file)
        if args.command == "tokens":
            for t in Lexer(load_source(path)).tokenize():
                print(t)
            return 0
        program = load_and_resolve(path)
        program_argv: list[str] = []
        for extra in getattr(args, "extra", []) or []:
            ep = pathlib.Path(extra)
            if ep.suffix == ".seal":
                program = merge_programs(program, load_and_resolve(ep))
            elif args.command in ("run", "debug"):
                # Non-.seal extras are the program's argv (e.g. cli_tool hello).
                program_argv.append(extra)
        check_program(program)
        if args.command == "check":
            print(f"OK: {args.file} passed SEAL {SEAL_VERSION} checks")
            return 0
        if args.command == "debug":
            path = pathlib.Path(args.file)
            program = load_and_resolve(path)
            check_program(program)
            interp = Interpreter(program, str(path), argv=program_argv)
            interp.trace = True
            try:
                interp.run()
            except SealError as e:
                print(e, file=sys.stderr)
                return 1
            return 0
        if args.command == "run":
            Interpreter(program, str(path), argv=program_argv).run()
            return 0
        if args.command == "compile":
            if args.emit_obj:
                out = pathlib.Path(args.output) if args.output else path.with_suffix(".o")
            else:
                out = pathlib.Path(args.output) if args.output else path.with_suffix("")
            c_path = pathlib.Path(args.emit_c) if args.emit_c else None
            if args.keep_c and c_path is None:
                c_path = out.with_suffix(".c")
            extra_objs = [str(pathlib.Path(x)) for x in (args.extra or []) if not str(x).endswith(".seal")]
            compile_to_native(
                program, out,
                keep_c=args.keep_c, c_path=c_path,
                extra_objs=extra_objs, link_flags=args.link,
                emit_obj=args.emit_obj,
            )
            print(f"OK: compiled {args.file} -> {out}")
            return 0
        if args.command == "build":
            out_base = pathlib.Path(args.output)
            if out_base.suffix:
                # treated as base path prefix
                obj_path = out_base.with_suffix(".o")
                hdr_path = out_base.with_suffix(".h")
                c_path = out_base.with_suffix(".c")
            else:
                out_base.mkdir(parents=True, exist_ok=True)
                stem = path.stem
                obj_path = out_base / f"{stem}.o"
                hdr_path = out_base / f"{stem}.h"
                c_path = out_base / f"{stem}.c"
            compile_to_native(program, obj_path, keep_c=True, c_path=c_path, emit_obj=True)
            guard = "".join(ch if ch.isalnum() else "_" for ch in hdr_path.stem.upper()) + "_H"
            hdr_path.write_text(generate_header(program, header_guard=guard), encoding="utf-8")
            print(f"OK: build {args.file} -> {obj_path}, {hdr_path}")
            return 0
        return 0
    except SealError as e:
        print(f"sealc: {e}", file=sys.stderr)
        return 1
    except RecursionError:
        print("sealc: error: maximum call depth exceeded", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
