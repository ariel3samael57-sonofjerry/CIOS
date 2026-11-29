#!/usr/bin/env python3
"""SEAL 3.5.0 — checker and tree-walking interpreter."""
from __future__ import annotations

import pathlib

from ast_nodes import (
    SealError,
    ArrayLit,
    Assign,
    Binary,
    Break,
    Call,
    Continue,
    EnumLit,
    Expr,
    ExprStmt,
    Field,
    FieldAssign,
    FnDecl,
    For,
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
    Name,
    Print,
    Program,
    Range,
    Return,
    Stmt,
    StructLit,
    TupleLit,
    Unary,
    Unsafe,
    While,
)


# ---------- Checker ----------
INT_TYPES = {
    "Int", "i8", "i16", "i32", "i64", "isize",
    "u8", "u16", "u32", "u64", "usize",
}
TYPES = INT_TYPES | {"Bool", "String", "Unit", "Any", "Array", "Tuple", "Ptr"}

def type_of_value(v):
    if v is None: return "Unit"
    if isinstance(v, bool): return "Bool"
    if isinstance(v, int): return "Int"
    if isinstance(v, str): return "String"
    if isinstance(v, list): return "Array"
    if isinstance(v, dict) and "__slice__" in v: return "Slice"
    if isinstance(v, dict) and "__struct__" in v: return v["__struct__"]
    return "Any"

# Byte sizes used by interpreter size_of / align_of and as defaults for C
_SIZE_OF = {
    "i8": 1, "u8": 1, "Bool": 1,
    "i16": 2, "u16": 2,
    "i32": 4, "u32": 4,
    "i64": 8, "u64": 8, "Int": 8, "isize": 8, "usize": 8,
    "Ptr": 8, "String": 8, "Unit": 0, "Any": 8, "Array": 8, "Slice": 16, "Tuple": 8,
}
_ALIGN_OF = {k: (1 if v <= 1 else (2 if v <= 2 else (4 if v <= 4 else 8))) for k, v in _SIZE_OF.items()}

def _size_of_value(v) -> int:
    if isinstance(v, str) and v in _SIZE_OF:
        return _SIZE_OF[v]
    if isinstance(v, bool): return 1
    if isinstance(v, int): return 8
    if isinstance(v, str): return len(v)  # byte length of string data
    if isinstance(v, list): return 8 * len(v)
    if isinstance(v, dict) and v.get("__slice__"): return 16
    if isinstance(v, dict) and v.get("__struct__"):
        return sum(_SIZE_OF.get("Int", 8) for k in v if k != "__struct__")
    return 8

def _align_of_value(v) -> int:
    if isinstance(v, str) and v in _ALIGN_OF:
        return _ALIGN_OF[v]
    return 8

def check_program(program: Program, current_file: str | None = None):
    structs = {s.name: s for s in program.structs}
    enums = {e.name: e for e in program.enums}
    funcs = {f.name: f for f in program.functions}
    # flatten modules: mod foo { fn bar } → foo_bar
    # private fns only under mangled name; pub also under short name if free
    for m in program.modules:
        for mf in m.functions:
            mangled = f"{m.name}_{mf.name}"
            if mangled in funcs:
                raise SealError(f"duplicate function from module: {mangled}")
            funcs[mangled] = mf
            if getattr(mf, "public", False) and mf.name not in funcs:
                funcs[mf.name] = mf
    # extern declarations participate in call resolution
    for ex in program.externs:
        funcs[ex.name] = Function(ex.name, ex.params, ex.return_type, [])
    # memcpy is a builtin (copies n array ELEMENTS, returns n) in both
    # backends; a declaration of that name could never be called (the
    # builtin wins in both backends) and only invites the old
    # builtin/extern divergence. The raw libc binding is libc_memcpy
    # (std/ffi). Reject loudly instead of silently shadowing.
    if "memcpy" in funcs:
        raise SealError(
            "memcpy is a builtin (copies n array elements, returns n) "
            "and cannot be redeclared; use libc_memcpy from std/ffi "
            "for the raw libc byte-copy"
        )

    def is_known_type(t: str) -> bool:
            base = t.lstrip("*")
            return (
                t in TYPES or base in TYPES or t in structs or base in structs
                or t in enums or base in enums or t == "Tuple" or t == "Ptr" or t == "File" or t == "IoResult" or t == "NetResult" or t == "Socket" or t == "Mutex" or t == "Thread"
                or base == "Ptr" or t.startswith("*")
            )

    for s in program.structs:
        for f in s.fields:
            if not is_known_type(f.type_name):
                raise SealError(f"struct {s.name}: unknown field type {f.type_name}")

    for f in program.functions:
        if not is_known_type(f.return_type):
            raise SealError(f"function {f.name}: unknown return type {f.return_type}")
        for p in f.params:
            if not is_known_type(p.type_name):
                raise SealError(f"function {f.name}: unknown parameter type {p.type_name}")

        scopes: list[dict[str, bool]] = [{p.name: False for p in f.params}]
        local_funcs: dict[str, Function] = {}
        loop_depth = 0
        BUILTINS = {
            "len": 1, "abs": 1, "min": 2, "max": 2,
            "size_of": 1, "align_of": 1, "memcpy": 3,
            "slice": 2,
            "buf_new": 1, "buf_len": 1, "buf_cap": 1,
            "buf_push": 2, "buf_get": 2, "buf_set": 3, "buf_free": 1,
            "mem_stats": 0, "mem_leaks": 0, "mem_track": 1,
            "str_len": 1, "str_ptr": 1,
            "file_open": 2, "file_read": 2, "file_write": 2, "file_close": 1,
            "file_exists": 1,
            "map_new": 0, "map_set": 3, "map_get": 2, "map_get_str": 2, "map_has": 2, "map_len": 1, "map_keys": 1, "map_clear": 1,
            "set_new": 0, "set_add": 2, "set_has": 2, "set_len": 1, "set_items": 1,
            "vec_new": 1, "vec_push": 2, "vec_get": 2, "vec_len": 1,
            "assert": 1, "assert_eq": 2,
            "try_file_open": 2, "try_read_to_string": 1, "try_write_string": 2,
            "tcp_connect": 2, "tcp_listen": 1, "tcp_accept": 1,
            "tcp_send": 2, "tcp_recv": 2, "tcp_close": 1,
            "http_get": 1, "time_now": 0, "time_now_ms": 0, "env_get": 1,
            "process_spawn": 1, "process_wait": 1, "path_exists": 1, "dir_create": 1, "file_remove": 1, "env_set": 2,
            "json_get": 2, "json_has": 2, "regex_match": 2, "regex_find": 2, "hash_fnv": 1, "args_count": 0, "args_get": 1, "path_join": 2, "dir_list": 1,
            "try_process_spawn": 1, "try_process_wait": 1, "map_get_or": 3,
            "mutex_new": 0, "mutex_lock": 1, "mutex_unlock": 1,
            "thread_spawn": 1, "thread_join": 1, "thread_sleep_ms": 1,
            "str_slice": 3, "str_split": 2, "str_join": 2,
            "str_contains": 2, "str_starts_with": 2, "str_ends_with": 2,
            "str_byte": 2, "str_replace": 3, "str_format": 2,
            "str_upper": 1, "str_lower": 1, "str_trim": 1,
        }

        def check_expr(e: Expr) -> str:
            if isinstance(e, Literal): return type_of_value(e.value)
            if isinstance(e, Name):
                for sc in reversed(scopes):
                    if e.value in sc: return "Any"
                # function reference as value
                if e.value in funcs or e.value in local_funcs:
                    return "Func"
                raise SealError(f"function {f.name}: undefined variable {e.value!r}")
            if isinstance(e, Call):
                if e.name in BUILTINS:
                    n = BUILTINS[e.name]
                    if len(e.args) != n:
                        raise SealError(f"function {f.name}: {e.name} expects {n} argument(s), got {len(e.args)}")
                    if e.name in ("size_of", "align_of"):
                        for a in e.args:
                            if isinstance(a, Name) and is_known_type(a.value):
                                continue
                            check_expr(a)
                    else:
                        for a in e.args:
                            check_expr(a)
                    if e.name == "slice":
                        return "Slice"
                    if e.name == "buf_new":
                        return "Buf"
                    if e.name == "buf_free":
                        return "Unit"
                    if e.name == "str_ptr":
                        return "*u8"
                    if e.name == "file_open":
                        return "File"
                    if e.name == "file_read":
                        return "String"
                    if e.name == "file_close":
                        return "Unit"
                    if e.name == "file_exists":
                        return "Bool"
                    if e.name == "map_new":
                        return "Map"
                    if e.name == "map_get_str":
                        return "String"
                    if e.name == "set_new":
                        return "Set"
                    if e.name in ("map_has", "set_has"):
                        return "Bool"
                    if e.name in ("map_keys", "set_items"):
                        return "Array"
                    if e.name == "vec_new":
                        return "Buf"
                    if e.name in ("assert", "assert_eq", "mutex_lock", "mutex_unlock", "thread_sleep_ms"):
                        return "Unit"
                    if e.name in ("try_file_open", "try_read_to_string", "try_write_string"):
                        return "IoResult"
                    if e.name in ("tcp_connect", "tcp_listen", "tcp_accept"):
                        return "NetResult"
                    if e.name == "tcp_send":
                        return "Int"
                    if e.name == "tcp_recv":
                        return "String"
                    if e.name == "tcp_close":
                        return "Unit"
                    if e.name == "http_get":
                        return "NetResult"
                    if e.name in ("time_now", "time_now_ms"):
                        return "Int"
                    if e.name == "env_get":
                        return "String"
                    if e.name == "mutex_new":
                        return "Mutex"
                    if e.name == "thread_spawn":
                        return "Thread"
                    if e.name == "thread_join":
                        return "Int"
                    if e.name in ("str_slice", "str_join", "str_replace", "str_format",
                                  "str_upper", "str_lower", "str_trim"):
                        return "String"
                    if e.name == "str_split":
                        return "Array"
                    if e.name in ("str_contains", "str_starts_with", "str_ends_with"):
                        return "Bool"
                    return "Int"
                target = local_funcs.get(e.name) or funcs.get(e.name)
                if target is None:
                    # maybe variable holding a function ref — allow any arity loosely
                    for sc in reversed(scopes):
                        if e.name in sc:
                            for a in e.args: check_expr(a)
                            return "Any"
                    raise SealError(f"function {f.name}: undefined function {e.name!r}")
                # modules v3: non-pub functions are private to their origin file
                if isinstance(target, Function):
                    t_origin = getattr(target, "origin", "") or ""
                    f_origin = getattr(f, "origin", "") or ""
                    if t_origin and f_origin and t_origin != f_origin and not getattr(target, "public", False):
                        if target.name != "main":
                            raise SealError(
                                f"function {f.name}: cannot call private function {e.name!r} "
                                f"(defined in another file; mark it pub)"
                            )
                if len(e.args) != len(target.params):
                    raise SealError(f"function {f.name}: {e.name} expects {len(target.params)} arg(s), got {len(e.args)}")
                for a in e.args: check_expr(a)
                return target.return_type
            if isinstance(e, MethodCall):
                # Enum.Variant(payload) construction
                if isinstance(e.object, Name) and e.object.value in enums:
                    variants = enums[e.object.value].variants
                    vmap = {v[0] if isinstance(v, tuple) else v: (v[1] if isinstance(v, tuple) else None) for v in variants}
                    if e.method not in vmap:
                        raise SealError(f"function {f.name}: unknown variant {e.object.value}.{e.method}")
                    for a in e.args:
                        check_expr(a)
                    return e.object.value
                check_expr(e.object)
                for a in e.args: check_expr(a)
                target = local_funcs.get(e.method) or funcs.get(e.method)
                if target is not None:
                    if len(e.args) + 1 != len(target.params):
                        raise SealError(
                            f"function {f.name}: method {e.method} expects {len(target.params)-1} arg(s), got {len(e.args)}"
                        )
                    return target.return_type
                return "Any"
            if isinstance(e, Unary):
                t = check_expr(e.right)
                if e.op == "!" and t not in ("Bool", "Any"):
                    raise SealError(f"function {f.name}: ! requires Bool")
                if e.op in ("-", "~") and t not in INT_TYPES and t != "Any":
                    raise SealError(f"function {f.name}: unary {e.op} requires integer")
                if e.op == "*" and t not in ("Ptr", "Any", "Array"):
                    # soft: allow Any
                    pass
                if e.op == "&":
                    return "Ptr"
                if e.op == "*":
                    return "Any"
                return "Bool" if e.op == "!" else "Int"
            if isinstance(e, Binary):
                lt = check_expr(e.left)
                rt = check_expr(e.right)
                intish = lambda t: t in INT_TYPES or t == "Any"
                if e.op == "+":
                    if lt in ("String", "Any") and rt in ("String", "Any"):
                        return "String"
                    if intish(lt) and intish(rt):
                        return "Int"
                    raise SealError(f"function {f.name}: + requires Int or String operands")
                if e.op in ("-", "*", "/", "%", "&", "|", "^", "<<", ">>") and not (intish(lt) and intish(rt)):
                    raise SealError(f"function {f.name}: operator {e.op} requires integer operands")
                if e.op in ("&&", "||") and (lt not in ("Bool", "Any") or rt not in ("Bool", "Any")):
                    raise SealError(f"function {f.name}: {e.op} requires Bool")
                if e.op in ("==", "!=", "<", "<=", ">", ">=", "&&", "||"):
                    return "Bool"
                return "Int"
            if isinstance(e, ArrayLit):
                for el in e.elements: check_expr(el)
                return "Array"
            if isinstance(e, Index):
                check_expr(e.array)
                it = check_expr(e.index)
                if it not in ("Int", "Any"):
                    raise SealError(f"function {f.name}: array index must be Int")
                return "Any"
            if isinstance(e, Field):
                # Enum.Variant form: object is Name of enum
                if isinstance(e.object, Name) and e.object.value in enums:
                    vnames = {v[0] if isinstance(v, tuple) else v for v in enums[e.object.value].variants}
                    if e.name not in vnames:
                        raise SealError(f"function {f.name}: unknown variant {e.object.value}.{e.name}")
                    return e.object.value
                check_expr(e.object)
                return "Any"
            if isinstance(e, TupleLit):
                for el in e.elements:
                    check_expr(el)
                return "Tuple"
            if isinstance(e, ModuleAccess):
                return "Any"
            if isinstance(e, EnumLit):
                return e.enum_name
            if isinstance(e, StructLit):
                if e.name not in structs:
                    raise SealError(f"function {f.name}: unknown struct {e.name}")
                sdef = structs[e.name]
                declared = {fd.name for fd in sdef.fields}
                given = {n for n, _ in e.fields}
                if given != declared:
                    missing = declared - given
                    extra = given - declared
                    msg = []
                    if missing: msg.append(f"missing {sorted(missing)}")
                    if extra: msg.append(f"unknown {sorted(extra)}")
                    raise SealError(f"function {f.name}: struct {e.name}: {'; '.join(msg)}")
                for _, fe in e.fields: check_expr(fe)
                return e.name
            if isinstance(e, Range):
                st = check_expr(e.start)
                en = check_expr(e.end)
                if st not in ("Int", "Any") or en not in ("Int", "Any"):
                    raise SealError(f"function {f.name}: range bounds must be Int")
                return "Range"
            raise SealError("internal checker error")

        def check_body(body: list[Stmt]):
            nonlocal loop_depth
            scopes.append({})
            for s in body:
                if isinstance(s, Let):
                    if s.name in scopes[-1]:
                        raise SealError(f"function {f.name}: duplicate binding {s.name!r}")
                    check_expr(s.expr)
                    scopes[-1][s.name] = s.mutable
                elif isinstance(s, Assign):
                    found = mutable = False
                    for sc in reversed(scopes):
                        if s.name in sc:
                            found = True
                            mutable = sc[s.name]
                            break
                    if not found:
                        raise SealError(f"function {f.name}: assignment to undefined {s.name!r}")
                    if not mutable:
                        raise SealError(f"function {f.name}: cannot assign to immutable {s.name!r}")
                    check_expr(s.expr)
                elif isinstance(s, IndexAssign):
                    check_expr(s.array)
                    it = check_expr(s.index)
                    if it not in ("Int", "Any"):
                        raise SealError(f"function {f.name}: array index must be Int")
                    check_expr(s.value)
                elif isinstance(s, FieldAssign):
                    check_expr(s.object)
                    check_expr(s.value)
                elif isinstance(s, Print):
                    check_expr(s.expr)
                elif isinstance(s, Return):
                    if s.expr: check_expr(s.expr)
                elif isinstance(s, If):
                    ct = check_expr(s.condition)
                    if ct not in ("Bool", "Any"):
                        raise SealError(f"function {f.name}: if condition must be Bool")
                    check_body(s.then_body)
                    if s.else_body: check_body(s.else_body)
                elif isinstance(s, While):
                    ct = check_expr(s.condition)
                    if ct not in ("Bool", "Any"):
                        raise SealError(f"function {f.name}: while condition must be Bool")
                    loop_depth += 1
                    check_body(s.body)
                    loop_depth -= 1
                elif isinstance(s, For):
                    check_expr(s.iterable)
                    loop_depth += 1
                    scopes.append({s.var: False})  # loop variable is immutable
                    check_body(s.body)
                    scopes.pop()
                    loop_depth -= 1
                elif isinstance(s, Break) or isinstance(s, Continue):
                    if loop_depth == 0:
                        raise SealError(f"function {f.name}: {type(s).__name__.lower()} outside of loop")
                elif isinstance(s, FnDecl):
                    nf = s.function
                    if nf.name in local_funcs or nf.name in funcs:
                        raise SealError(f"function {f.name}: duplicate nested function {nf.name!r}")
                    local_funcs[nf.name] = nf
                    for p in nf.params:
                        if not is_known_type(p.type_name):
                            raise SealError(f"nested {nf.name}: unknown param type {p.type_name}")
                elif isinstance(s, Unsafe):
                    check_body(s.body)
                elif isinstance(s, Match):
                    check_expr(s.expr)
                    for arm in s.arms:
                        if arm.binding:
                            scopes.append({arm.binding: False})
                            check_body(arm.body)
                            scopes.pop()
                        else:
                            check_body(arm.body)
                elif isinstance(s, ExprStmt):
                    check_expr(s.expr)
            scopes.pop()

        check_body(f.body)

    has_export = any(getattr(f, "exported", False) for f in program.functions)
    if "main" not in funcs and not has_export:
        raise SealError("program must define fn main(...) or at least one export fn")
    if "main" in funcs and funcs["main"].params:
        raise SealError("fn main must not take parameters")
    return funcs, structs

# ---------- Interpreter ----------
class ReturnSignal(Exception):
    def __init__(self, value): self.value = value

class BreakSignal(Exception): pass
class ContinueSignal(Exception): pass

class FuncRefValue:
    """Runtime representation of a first-class function."""
    def __init__(self, name: str):
        self.name = name
    def __repr__(self):
        return f"<fn {self.name}>"

class Interpreter:
    def __init__(self, program: Program, source_file: str | None = None,
                 argv: list | None = None):
        # Program argv, explicit: args_count/args_get must see the Seal
        # program's arguments, never sealc's own sys.argv (which used to
        # leak in, so `sealc run cli_tool.seal` saw "run" as arg 0).
        self.argv = list(argv) if argv is not None else []
        self.program = {f.name: f for f in program.functions}
        for m in program.modules:
            for mf in m.functions:
                self.program[f"{m.name}_{mf.name}"] = mf
                if mf.name not in self.program:
                    self.program[mf.name] = mf
        self.structs = {s.name: s for s in program.structs}
        self.enums = {e.name: e for e in program.enums}
        self.local_funcs: dict[str, Function] = {}
        self.steps = 0
        self.source_file = source_file
        self.call_stack: list[str] = []
        self.trace = False
        # Memory tracking (interpreter): buffer live set + counters
        self.mem_track_enabled = True
        self.mem_next_id = 1
        self.mem_live: dict[int, dict] = {}  # id -> {kind, cap, stack}
        self.mem_allocs = 0
        self.mem_frees = 0
        self.mem_double_frees = 0
        self.mem_use_after_free = 0
        # Spawned processes, kept alive so CPython's GC cannot reap a
        # child (via Popen.__del__) before process_wait runs on its pid.
        self._procs = {}

    def run(self):
        result = self.call("main", [])
        if self.mem_track_enabled and self.mem_live:
            n = len(self.mem_live)
            print(f"sealc: warning: {n} buffer leak(s) at exit (use mem_leaks() / mem_stats())", flush=True)
        return result

    def resolve_fn(self, name: str) -> Function | None:
        return self.local_funcs.get(name) or self.program.get(name)

    def call(self, name, args, extra_locals: dict | None = None):
        if self.trace:
            print(f"trace: enter {name}", flush=True)
        f = self.resolve_fn(name)
        if f is None:
            raise SealError(
                f"runtime: unknown function {name}",
                file=self.source_file,
                stack=list(self.call_stack),
            )
        if len(args) != len(f.params):
            raise SealError(
                f"runtime: {name} expects {len(f.params)} arguments, got {len(args)}",
                file=self.source_file,
                stack=list(self.call_stack) + [name],
            )
        env = {p.name: v for p, v in zip(f.params, args)}
        if extra_locals:
            env.update(extra_locals)
        saved_locals = self.local_funcs
        self.local_funcs = dict(saved_locals)
        self.call_stack.append(name)
        try:
            self.exec_body(f.body, env)
        except ReturnSignal as r:
            return r.value
        except SealError as e:
            if not e.stack:
                raise SealError(e.message, e.line, e.col, e.file or self.source_file, list(self.call_stack))
            raise
        finally:
            self.call_stack.pop()
            self.local_funcs = saved_locals
        return None

    def eval(self, e: Expr, env: dict):
        if isinstance(e, Literal): return e.value
        if isinstance(e, Name):
            if e.value in env:
                return env[e.value]
            # bare function name → function reference
            if self.resolve_fn(e.value) is not None:
                return FuncRefValue(e.value)
            raise SealError(f"runtime: undefined variable {e.value}")
        if isinstance(e, Call):
            # size_of/align_of may take a type name that is not a variable
            if e.name in ("size_of", "align_of") and e.args and isinstance(e.args[0], Name):
                tn = e.args[0].value
                if e.name == "size_of" and tn in _SIZE_OF:
                    return _SIZE_OF[tn]
                if e.name == "align_of" and tn in _ALIGN_OF:
                    return _ALIGN_OF[tn]
            # thread_spawn(fn_name) — pass Name as function name string without looking up variable
            if e.name == "thread_spawn" and e.args and isinstance(e.args[0], Name):
                import threading
                fname = e.args[0].value
                interp = self
                result_box = {"value": None, "error": None}
                def runner(fn=fname, box=result_box):
                    try:
                        box["value"] = interp.call(fn, [])
                    except Exception as ex:
                        box["error"] = ex
                th = threading.Thread(target=runner, daemon=True)
                th.start()
                return {"__thread__": True, "thread": th, "result": result_box, "name": fname}
            args = [self.eval(a, env) for a in e.args]
            # builtins
            if e.name == "len":
                arr = args[0]
                if isinstance(arr, dict) and arr.get("__slice__"):
                    return arr["len"]
                if not isinstance(arr, list):
                    raise SealError("runtime: len() requires an array or slice")
                return len(arr)
            if e.name == "abs":
                return abs(args[0])
            if e.name == "min":
                return min(args[0], args[1])
            if e.name == "max":
                return max(args[0], args[1])
            if e.name == "size_of":
                # Allow size_of(i32) where arg is type name Name not evaluated
                if isinstance(e.args[0], Name) and e.args[0].value in _SIZE_OF:
                    return _SIZE_OF[e.args[0].value]
                return _size_of_value(args[0])
            if e.name == "align_of":
                if isinstance(e.args[0], Name) and e.args[0].value in _ALIGN_OF:
                    return _ALIGN_OF[e.args[0].value]
                return _align_of_value(args[0])
            if e.name == "slice":
                base, n = args[0], int(args[1])
                if isinstance(base, list):
                    return {"__slice__": True, "data": base, "len": min(n, len(base)), "off": 0}
                if isinstance(base, dict) and base.get("__ptr__"):
                    return {"__slice__": True, "ptr": base, "len": n, "off": 0}
                return {"__slice__": True, "data": [base], "len": 1, "off": 0}
            if e.name == "buf_new":
                cap = max(0, int(args[0]))
                bid = self.mem_next_id
                self.mem_next_id += 1
                self.mem_allocs += 1
                buf = {"__buf__": True, "data": [], "cap": cap, "__id__": bid, "__freed__": False}
                if self.mem_track_enabled:
                    self.mem_live[bid] = {"kind": "buf", "cap": cap, "stack": list(self.call_stack)}
                return buf
            if e.name == "buf_len":
                b = args[0]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: buf_len expects a buffer")
                if b.get("__freed__"):
                    self.mem_use_after_free += 1
                    raise SealError("runtime: use after free (buf_len)", file=self.source_file, stack=list(self.call_stack))
                return len(b["data"])
            if e.name == "buf_cap":
                b = args[0]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: buf_cap expects a buffer")
                if b.get("__freed__"):
                    self.mem_use_after_free += 1
                    raise SealError("runtime: use after free (buf_cap)", file=self.source_file, stack=list(self.call_stack))
                return b["cap"]
            if e.name == "buf_push":
                b, v = args[0], args[1]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: buf_push expects a buffer")
                if b.get("__freed__"):
                    self.mem_use_after_free += 1
                    raise SealError("runtime: use after free (buf_push)", file=self.source_file, stack=list(self.call_stack))
                if len(b["data"]) >= b["cap"]:
                    b["cap"] = max(4, b["cap"] * 2)
                b["data"].append(v)
                return len(b["data"])
            if e.name == "buf_get":
                b, i = args[0], int(args[1])
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: buf_get expects a buffer")
                if b.get("__freed__"):
                    self.mem_use_after_free += 1
                    raise SealError("runtime: use after free (buf_get)", file=self.source_file, stack=list(self.call_stack))
                if i < 0 or i >= len(b["data"]):
                    raise SealError(f"runtime: buf index {i} out of bounds")
                return b["data"][i]
            if e.name == "buf_set":
                b, i, v = args[0], int(args[1]), args[2]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: buf_set expects a buffer")
                if b.get("__freed__"):
                    self.mem_use_after_free += 1
                    raise SealError("runtime: use after free (buf_set)", file=self.source_file, stack=list(self.call_stack))
                if i < 0 or i >= len(b["data"]):
                    raise SealError(f"runtime: buf index {i} out of bounds")
                b["data"][i] = v
                return v
            if e.name == "buf_free":
                b = args[0]
                if isinstance(b, dict) and b.get("__buf__"):
                    if b.get("__freed__"):
                        self.mem_double_frees += 1
                        raise SealError(
                            "runtime: double free of buffer",
                            file=self.source_file,
                            stack=list(self.call_stack),
                        )
                    b["__freed__"] = True
                    b["data"].clear()
                    b["cap"] = 0
                    self.mem_frees += 1
                    bid = b.get("__id__")
                    if bid is not None:
                        self.mem_live.pop(bid, None)
                return None
            if e.name == "mem_track":
                self.mem_track_enabled = bool(args[0])
                return None
            if e.name == "mem_stats":
                # live buffers currently tracked
                return len(self.mem_live)
            if e.name == "mem_leaks":
                return len(self.mem_live)
            if e.name == "str_len":
                s = args[0]
                if not isinstance(s, str):
                    raise SealError("runtime: str_len expects a string")
                return len(s.encode("utf-8"))
            if e.name == "str_ptr":
                s = args[0]
                if not isinstance(s, str):
                    raise SealError("runtime: str_ptr expects a string")
                return {"__ptr__": True, "bytes": list(s.encode("utf-8")), "cell": [s]}
            if e.name == "file_open":
                path, mode = args[0], args[1]
                if not isinstance(path, str) or not isinstance(mode, str):
                    raise SealError("runtime: file_open(path, mode) expects strings")
                try:
                    fh = open(path, mode, encoding="utf-8" if "b" not in mode else None)
                except OSError as ex:
                    raise SealError(f"runtime: file_open failed: {ex}")
                return {"__file__": True, "fh": fh, "path": path, "mode": mode}
            if e.name == "file_read":
                fobj, n = args[0], int(args[1])
                if not (isinstance(fobj, dict) and fobj.get("__file__")):
                    raise SealError("runtime: file_read expects a file handle")
                data = fobj["fh"].read(n)
                if isinstance(data, bytes):
                    return data.decode("utf-8", errors="replace")
                return data
            if e.name == "file_write":
                fobj, s = args[0], args[1]
                if not (isinstance(fobj, dict) and fobj.get("__file__")):
                    raise SealError("runtime: file_write expects a file handle")
                if not isinstance(s, str):
                    raise SealError("runtime: file_write expects a string")
                n = fobj["fh"].write(s)
                fobj["fh"].flush()
                return n if isinstance(n, int) else len(s)
            if e.name == "file_close":
                fobj = args[0]
                if isinstance(fobj, dict) and fobj.get("__file__"):
                    fobj["fh"].close()
                    fobj["__file__"] = False
                return None
            if e.name == "file_exists":
                path = args[0]
                if not isinstance(path, str):
                    raise SealError("runtime: file_exists expects a string path")
                return pathlib.Path(path).exists()
            if e.name == "map_new":
                return {"__map__": True, "data": {}}
            if e.name == "map_set":
                m, k, v = args[0], args[1], args[2]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_set expects a map")
                m["data"][k] = v
                return v
            if e.name == "map_get":
                m, k = args[0], args[1]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_get expects a map")
                if k not in m["data"]:
                    raise SealError(f"runtime: map key not found: {k!r}")
                return m["data"][k]
            if e.name == "map_get_str":
                m, k = args[0], args[1]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_get_str expects a map")
                if k not in m["data"]:
                    raise SealError(f"runtime: map key not found: {k!r}")
                return str(m["data"][k])
            if e.name == "map_has":
                m, k = args[0], args[1]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_has expects a map")
                return k in m["data"]
            if e.name == "map_len":
                m = args[0]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_len expects a map")
                return len(m["data"])
            if e.name == "map_keys":
                m = args[0]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_keys expects a map")
                return list(m["data"].keys())
            if e.name == "map_clear":
                m = args[0]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_clear expects a map")
                m["data"].clear()
                return None
            if e.name == "set_new":
                return {"__set__": True, "data": set()}
            if e.name == "set_add":
                s, v = args[0], args[1]
                if not (isinstance(s, dict) and s.get("__set__")):
                    raise SealError("runtime: set_add expects a set")
                s["data"].add(v)
                return len(s["data"])
            if e.name == "set_has":
                s, v = args[0], args[1]
                if not (isinstance(s, dict) and s.get("__set__")):
                    raise SealError("runtime: set_has expects a set")
                return v in s["data"]
            if e.name == "set_len":
                s = args[0]
                if not (isinstance(s, dict) and s.get("__set__")):
                    raise SealError("runtime: set_len expects a set")
                return len(s["data"])
            if e.name == "set_items":
                s = args[0]
                if not (isinstance(s, dict) and s.get("__set__")):
                    raise SealError("runtime: set_items expects a set")
                return list(s["data"])
            if e.name == "vec_new":
                return {"__buf__": True, "data": [], "cap": max(0, int(args[0]))}
            if e.name == "vec_push":
                # alias of buf_push
                b, v = args[0], args[1]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: vec_push expects a vector")
                if len(b["data"]) >= b["cap"]:
                    b["cap"] = max(4, b["cap"] * 2)
                b["data"].append(v)
                return len(b["data"])
            if e.name == "vec_get":
                b, i = args[0], int(args[1])
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: vec_get expects a vector")
                return b["data"][i]
            if e.name == "vec_len":
                b = args[0]
                if not (isinstance(b, dict) and b.get("__buf__")):
                    raise SealError("runtime: vec_len expects a vector")
                return len(b["data"])
            if e.name == "assert":
                if not args[0]:
                    raise SealError("runtime: assert failed")
                return None
            if e.name == "assert_eq":
                if args[0] != args[1]:
                    raise SealError(f"runtime: assert_eq failed: {args[0]!r} != {args[1]!r}")
                return None
            if e.name == "mutex_new":
                import threading
                return {"__mutex__": True, "lock": threading.Lock()}
            if e.name == "mutex_lock":
                m = args[0]
                if not (isinstance(m, dict) and m.get("__mutex__")):
                    raise SealError("runtime: mutex_lock expects a mutex")
                m["lock"].acquire()
                return None
            if e.name == "mutex_unlock":
                m = args[0]
                if not (isinstance(m, dict) and m.get("__mutex__")):
                    raise SealError("runtime: mutex_unlock expects a mutex")
                m["lock"].release()
                return None
            if e.name == "thread_join":
                th = args[0]
                if not (isinstance(th, dict) and th.get("__thread__")):
                    raise SealError("runtime: thread_join expects a thread")
                th["thread"].join()
                if th["result"]["error"]:
                    raise SealError(f"runtime: thread error: {th['result']['error']}")
                v = th["result"]["value"]
                return 0 if v is None else v
            if e.name == "thread_sleep_ms":
                import time
                time.sleep(max(0, int(args[0])) / 1000.0)
                return None
            if e.name == "try_file_open":
                path, mode = args[0], args[1]
                if not isinstance(path, str) or not isinstance(mode, str):
                    return {"__enum__": "IoResult", "variant": "Err", "payload": "try_file_open: bad args"}
                try:
                    fh = open(path, mode, encoding="utf-8" if "b" not in mode else None)
                    handle = {"__file__": True, "fh": fh, "path": path, "mode": mode}
                    return {"__enum__": "IoResult", "variant": "Ok", "payload": handle}
                except OSError as ex:
                    return {"__enum__": "IoResult", "variant": "Err", "payload": str(ex)}
            if e.name == "try_read_to_string":
                path = args[0]
                if not isinstance(path, str):
                    return {"__enum__": "IoResult", "variant": "Err", "payload": "try_read_to_string: bad path"}
                try:
                    data = pathlib.Path(path).read_text(encoding="utf-8")
                    return {"__enum__": "IoResult", "variant": "Ok", "payload": data}
                except OSError as ex:
                    return {"__enum__": "IoResult", "variant": "Err", "payload": str(ex)}
            if e.name == "try_write_string":
                path, data = args[0], args[1]
                if not isinstance(path, str) or not isinstance(data, str):
                    return {"__enum__": "IoResult", "variant": "Err", "payload": "try_write_string: bad args"}
                try:
                    pathlib.Path(path).write_text(data, encoding="utf-8")
                    return {"__enum__": "IoResult", "variant": "Ok", "payload": len(data)}
                except OSError as ex:
                    return {"__enum__": "IoResult", "variant": "Err", "payload": str(ex)}
            if e.name == "tcp_connect":
                import socket as _socket
                host, port = args[0], int(args[1])
                if not isinstance(host, str):
                    return {"__enum__": "NetResult", "variant": "Err", "payload": "tcp_connect: host must be string"}
                try:
                    s = _socket.create_connection((host, port), timeout=10)
                    return {"__enum__": "NetResult", "variant": "Ok", "payload": {"__sock__": True, "s": s}}
                except OSError as ex:
                    return {"__enum__": "NetResult", "variant": "Err", "payload": str(ex)}
            if e.name == "tcp_listen":
                import socket as _socket
                port = int(args[0])
                try:
                    s = _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM)
                    s.setsockopt(_socket.SOL_SOCKET, _socket.SO_REUSEADDR, 1)
                    s.bind(("0.0.0.0", port))
                    s.listen(8)
                    return {"__enum__": "NetResult", "variant": "Ok", "payload": {"__sock__": True, "s": s, "listen": True}}
                except OSError as ex:
                    return {"__enum__": "NetResult", "variant": "Err", "payload": str(ex)}
            if e.name == "tcp_accept":
                sock = args[0]
                if isinstance(sock, dict) and sock.get("__enum__") == "NetResult" and sock.get("variant") == "Ok":
                    sock = sock["payload"]
                if not (isinstance(sock, dict) and sock.get("__sock__")):
                    return {"__enum__": "NetResult", "variant": "Err", "payload": "tcp_accept: not a socket"}
                try:
                    conn, addr = sock["s"].accept()
                    return {"__enum__": "NetResult", "variant": "Ok", "payload": {"__sock__": True, "s": conn, "addr": list(addr)}}
                except OSError as ex:
                    return {"__enum__": "NetResult", "variant": "Err", "payload": str(ex)}
            if e.name == "tcp_send":
                sock, data = args[0], args[1]
                if isinstance(sock, dict) and sock.get("__enum__") == "NetResult" and sock.get("variant") == "Ok":
                    sock = sock["payload"]
                if not (isinstance(sock, dict) and sock.get("__sock__")):
                    raise SealError("runtime: tcp_send expects a socket")
                if not isinstance(data, str):
                    data = str(data)
                raw = data.encode("utf-8")
                sock["s"].sendall(raw)
                return len(raw)
            if e.name == "tcp_recv":
                sock, n = args[0], int(args[1])
                if isinstance(sock, dict) and sock.get("__enum__") == "NetResult" and sock.get("variant") == "Ok":
                    sock = sock["payload"]
                if not (isinstance(sock, dict) and sock.get("__sock__")):
                    raise SealError("runtime: tcp_recv expects a socket")
                data = sock["s"].recv(max(0, n))
                return data.decode("utf-8", errors="replace")
            if e.name == "tcp_close":
                sock = args[0]
                if isinstance(sock, dict) and sock.get("__enum__") == "NetResult" and sock.get("variant") == "Ok":
                    sock = sock["payload"]
                if isinstance(sock, dict) and sock.get("__sock__"):
                    try:
                        sock["s"].close()
                    except OSError:
                        pass
                return None
            if e.name == "http_get":
                import urllib.request
                url = args[0]
                if not isinstance(url, str):
                    return {"__enum__": "NetResult", "variant": "Err", "payload": "http_get: url must be string"}
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": "SEAL/1.0"})
                    with urllib.request.urlopen(req, timeout=15) as resp:
                        body = resp.read(1 << 20).decode("utf-8", errors="replace")
                    return {"__enum__": "NetResult", "variant": "Ok", "payload": body}
                except Exception as ex:
                    return {"__enum__": "NetResult", "variant": "Err", "payload": str(ex)}
            if e.name == "time_now":
                import time
                return int(time.time())
            if e.name == "time_now_ms":
                import time
                return int(time.time() * 1000)
            if e.name == "env_get":
                import os
                key = args[0]
                if not isinstance(key, str):
                    raise SealError("runtime: env_get expects a string key")
                return os.environ.get(key, "")
            if e.name == "process_spawn":
                import subprocess
                cmd = args[0]
                if not isinstance(cmd, str):
                    raise SealError("runtime: process_spawn expects a command string")
                # simple shell form for portability in interpreter
                proc = subprocess.Popen(cmd, shell=True)
                self._procs[int(proc.pid)] = proc
                return int(proc.pid)
            if e.name == "process_wait":
                import os, time
                pid = int(args[0])
                proc = self._procs.pop(pid, None)
                if proc is not None:
                    rc = proc.wait()
                    return rc if rc >= 0 else -1
                while True:
                    wpid, status = os.waitpid(pid, 0)
                    if wpid == pid:
                        return os.WEXITSTATUS(status) if os.WIFEXITED(status) else -1
            if e.name == "try_process_spawn":
                import subprocess
                cmd = args[0]
                if not isinstance(cmd, str):
                    return {"__enum__": "IoResult", "variant": "Err", "payload": "try_process_spawn: bad cmd"}
                try:
                    proc = subprocess.Popen(cmd, shell=True)
                    self._procs[int(proc.pid)] = proc
                    return {"__enum__": "IoResult", "variant": "Ok", "payload": int(proc.pid)}
                except OSError as ex:
                    return {"__enum__": "IoResult", "variant": "Err", "payload": str(ex)}
            if e.name == "try_process_wait":
                import os
                pid = int(args[0])
                proc = self._procs.pop(pid, None)
                if proc is not None:
                    rc = proc.wait()
                    code = rc if rc >= 0 else -1
                    return {"__enum__": "IoResult", "variant": "Ok", "payload": code}
                try:
                    wpid, status = os.waitpid(pid, 0)
                    if wpid != pid:
                        return {"__enum__": "IoResult", "variant": "Err", "payload": "waitpid mismatch"}
                    code = os.WEXITSTATUS(status) if os.WIFEXITED(status) else -1
                    return {"__enum__": "IoResult", "variant": "Ok", "payload": code}
                except OSError as ex:
                    return {"__enum__": "IoResult", "variant": "Err", "payload": str(ex)}
            if e.name == "map_get_or":
                m, k, default = args[0], args[1], args[2]
                if not (isinstance(m, dict) and m.get("__map__")):
                    raise SealError("runtime: map_get_or expects a map")
                return m["data"][k] if k in m["data"] else default
            if e.name == "path_exists":
                import os
                path = args[0]
                if not isinstance(path, str):
                    raise SealError("runtime: path_exists expects a string")
                return os.path.exists(path)
            if e.name == "dir_create":
                import os
                path = args[0]
                if not isinstance(path, str):
                    raise SealError("runtime: dir_create expects a string")
                os.makedirs(path, exist_ok=True)
                return True
            if e.name == "file_remove":
                import os
                path = args[0]
                if not isinstance(path, str):
                    raise SealError("runtime: file_remove expects a string")
                try:
                    os.remove(path)
                    return True
                except OSError:
                    return False
            if e.name == "env_set":
                import os
                k, v = args[0], args[1]
                if not isinstance(k, str) or not isinstance(v, str):
                    raise SealError("runtime: env_set expects strings")
                os.environ[k] = v
                return True
            if e.name == "json_get":
                import json as _json
                s, key = args[0], args[1]
                try:
                    obj = _json.loads(s) if isinstance(s, str) else s
                    if isinstance(obj, dict) and isinstance(key, str):
                        return str(obj.get(key, ""))
                    return ""
                except Exception:
                    return ""
            if e.name == "json_has":
                import json as _json
                s, key = args[0], args[1]
                try:
                    obj = _json.loads(s) if isinstance(s, str) else s
                    return isinstance(obj, dict) and isinstance(key, str) and key in obj
                except Exception:
                    return False
            if e.name == "regex_find":
                import re
                pat, s = args[0], args[1]
                if not isinstance(pat, str) or not isinstance(s, str):
                    return ""
                try:
                    m = re.search(pat, s)
                except re.error:
                    return ""
                return m.group(0) if m else ""
            if e.name == "hash_fnv":
                s = args[0]
                if not isinstance(s, str):
                    return 0
                h = 2166136261
                for c in s.encode():
                    h ^= c
                    h = (h * 16777619) & 0xFFFFFFFF
                return h
            if e.name == "regex_match":
                import re
                pat, s = args[0], args[1]
                if not isinstance(pat, str) or not isinstance(s, str):
                    return False
                try:
                    return bool(re.search(pat, s))
                except re.error:
                    return False
            if e.name == "args_count":
                return len(self.argv)
            if e.name == "args_get":
                i = int(args[0])
                return self.argv[i] if 0 <= i < len(self.argv) else ""
            if e.name == "path_join":
                import os
                a, b = args[0], args[1]
                return os.path.join(str(a), str(b))
            if e.name == "dir_list":
                import os
                p = args[0]
                if not isinstance(p, str) or not os.path.isdir(p):
                    return ""
                return ",".join(sorted(os.listdir(p))[:32])
            if e.name == "str_slice":
                s, start, end = args[0], int(args[1]), int(args[2])
                if not isinstance(s, str):
                    raise SealError("runtime: str_slice expects a string")
                return s[start:end]
            if e.name == "str_split":
                s, sep = args[0], args[1]
                if not isinstance(s, str) or not isinstance(sep, str):
                    raise SealError("runtime: str_split expects strings")
                return s.split(sep) if sep else list(s)
            if e.name == "str_join":
                parts, sep = args[0], args[1]
                if not isinstance(parts, list) or not isinstance(sep, str):
                    raise SealError("runtime: str_join expects (array, string)")
                return sep.join(str(p) for p in parts)
            if e.name == "str_contains":
                s, sub = args[0], args[1]
                return isinstance(s, str) and isinstance(sub, str) and sub in s
            if e.name == "str_starts_with":
                s, sub = args[0], args[1]
                return isinstance(s, str) and isinstance(sub, str) and s.startswith(sub)
            if e.name == "str_ends_with":
                s, sub = args[0], args[1]
                return isinstance(s, str) and isinstance(sub, str) and s.endswith(sub)
            if e.name == "str_byte":
                s, i = args[0], int(args[1])
                if not isinstance(s, str):
                    raise SealError("runtime: str_byte expects a string")
                b = s.encode("utf-8")
                if i < 0 or i >= len(b):
                    raise SealError(f"runtime: str_byte index {i} out of bounds")
                return b[i]
            if e.name == "str_replace":
                s, old, new = args[0], args[1], args[2]
                if not all(isinstance(x, str) for x in (s, old, new)):
                    raise SealError("runtime: str_replace expects strings")
                return s.replace(old, new)
            if e.name == "str_format":
                fmt, arg = args[0], args[1]
                if not isinstance(fmt, str):
                    raise SealError("runtime: str_format expects a format string")
                return fmt.replace("{}", str(arg), 1)
            if e.name == "str_upper":
                if not isinstance(args[0], str):
                    raise SealError("runtime: str_upper expects a string")
                return args[0].upper()
            if e.name == "str_lower":
                if not isinstance(args[0], str):
                    raise SealError("runtime: str_lower expects a string")
                return args[0].lower()
            if e.name == "str_trim":
                if not isinstance(args[0], str):
                    raise SealError("runtime: str_trim expects a string")
                return args[0].strip()
            if e.name == "memcpy":
                # memcpy(dst_slice_or_list, src, n) — best-effort for lists
                dst, src, n = args[0], args[1], int(args[2])
                if isinstance(dst, list) and isinstance(src, list):
                    for i in range(min(n, len(dst), len(src))):
                        dst[i] = src[i]
                    return n
                return 0
            # variable holding a function ref?
            if e.name in env and isinstance(env[e.name], FuncRefValue):
                return self.call(env[e.name].name, args)
            return self.call(e.name, args)
        if isinstance(e, MethodCall):
            # Enum.Variant(payload)
            if isinstance(e.object, Name) and e.object.value in self.enums:
                variants = self.enums[e.object.value].variants
                vnames = {v[0] if isinstance(v, tuple) else v for v in variants}
                if e.method not in vnames:
                    raise SealError(f"runtime: unknown variant {e.object.value}.{e.method}")
                payload = self.eval(e.args[0], env) if e.args else None
                return {"__enum__": e.object.value, "variant": e.method, "payload": payload}
            obj = self.eval(e.object, env)
            args = [obj] + [self.eval(a, env) for a in e.args]
            return self.call(e.method, args)
        if isinstance(e, Unary):
            v = self.eval(e.right, env)
            if e.op == "!":
                return not v
            if e.op == "-":
                return -v
            if e.op == "~":
                return ~int(v)
            if e.op == "&":
                # address-of: box a mutable cell reference
                return {"__ptr__": True, "cell": [v]}
            if e.op == "*":
                if isinstance(v, dict) and v.get("__ptr__"):
                    return v["cell"][0]
                raise SealError("runtime: deref of non-pointer")
            raise SealError(f"runtime: bad unary {e.op}")
        if isinstance(e, Binary):
            a = self.eval(e.left, env)
            if e.op == "&&" and not a: return False
            if e.op == "||" and a: return True
            b = self.eval(e.right, env)
            if e.op == "+":
                if isinstance(a, str) or isinstance(b, str):
                    return str(a) + str(b)
                # pointer + offset
                if isinstance(a, dict) and a.get("__ptr__") and isinstance(b, int):
                    return {"__ptr__": True, "cell": a["cell"], "off": a.get("off", 0) + b}
                if isinstance(b, dict) and b.get("__ptr__") and isinstance(a, int):
                    return {"__ptr__": True, "cell": b["cell"], "off": b.get("off", 0) + a}
                return a + b
            def _eq(x, y):
                if isinstance(x, dict) and isinstance(y, dict) and "__enum__" in x and "__enum__" in y:
                    return x["__enum__"] == y["__enum__"] and x["variant"] == y["variant"]
                return x == y
            ops = {
                "-": lambda: a - b, "*": lambda: a * b,
                "/": lambda: a // b, "%": lambda: a % b,
                "&": lambda: a & b, "|": lambda: a | b, "^": lambda: a ^ b,
                "<<": lambda: a << b, ">>": lambda: a >> b,
                "==": lambda: _eq(a, b), "!=": lambda: not _eq(a, b),
                "<": lambda: a < b, "<=": lambda: a <= b,
                ">": lambda: a > b, ">=": lambda: a >= b,
                "&&": lambda: bool(a and b), "||": lambda: bool(a or b),
            }
            if e.op in ("/", "%") and b == 0:
                raise SealError("runtime: division by zero")
            try:
                return ops[e.op]()
            except (TypeError, ValueError) as ex:
                raise SealError(f"runtime: invalid operands for {e.op}: {ex}")
        if isinstance(e, ArrayLit):
            return [self.eval(el, env) for el in e.elements]
        if isinstance(e, Index):
            arr = self.eval(e.array, env)
            idx = self.eval(e.index, env)
            if not isinstance(idx, int):
                raise SealError("runtime: array index must be integer")
            if isinstance(arr, dict) and arr.get("__slice__"):
                data = arr.get("data")
                if not isinstance(data, list):
                    raise SealError("runtime: slice has no indexable data")
                off = arr.get("off", 0)
                if idx < 0 or idx >= arr["len"]:
                    raise SealError(f"runtime: slice index {idx} out of bounds")
                return data[off + idx]
            if not isinstance(arr, list):
                raise SealError("runtime: indexing non-array")
            if idx < 0 or idx >= len(arr):
                raise SealError(f"runtime: array index {idx} out of bounds (len={len(arr)})")
            return arr[idx]
        if isinstance(e, Field):
            # Enum.Variant: Color.Red (unit)
            if isinstance(e.object, Name) and e.object.value in self.enums:
                variants = self.enums[e.object.value].variants
                vnames = {v[0] if isinstance(v, tuple) else v for v in variants}
                if e.name not in vnames:
                    raise SealError(f"runtime: unknown variant {e.object.value}.{e.name}")
                return {"__enum__": e.object.value, "variant": e.name, "payload": None}
            obj = self.eval(e.object, env)
            # tuple index
            if isinstance(obj, tuple):
                try:
                    idx = int(e.name)
                except ValueError:
                    raise SealError(f"runtime: invalid tuple index {e.name!r}")
                if idx < 0 or idx >= len(obj):
                    raise SealError(f"runtime: tuple index {idx} out of bounds")
                return obj[idx]
            if not isinstance(obj, dict) or "__struct__" not in obj:
                raise SealError("runtime: field access on non-struct")
            if e.name not in obj:
                raise SealError(f"runtime: struct has no field {e.name!r}")
            return obj[e.name]
        if isinstance(e, TupleLit):
            return tuple(self.eval(el, env) for el in e.elements)
        if isinstance(e, ModuleAccess):
            # treat as function reference
            mangled = f"{e.module}_{e.name}"
            if self.resolve_fn(mangled):
                return FuncRefValue(mangled)
            raise SealError(f"runtime: unknown module member {e.module}::{e.name}")
        if isinstance(e, StructLit):
            if e.name not in self.structs:
                raise SealError(f"runtime: unknown struct {e.name}")
            inst = {"__struct__": e.name}
            for fname, fexpr in e.fields:
                inst[fname] = self.eval(fexpr, env)
            return inst
        if isinstance(e, Range):
            start = self.eval(e.start, env)
            end = self.eval(e.end, env)
            if not isinstance(start, int) or not isinstance(end, int):
                raise SealError("runtime: range bounds must be integers")
            return list(range(start, end))
        raise SealError("runtime: unsupported expression")

    def exec_body(self, body: list[Stmt], env: dict):
        for s in body:
            self.steps += 1
            if self.steps > 1_000_000:
                raise SealError("runtime: instruction limit exceeded")
            if isinstance(s, Let):
                env[s.name] = self.eval(s.expr, env)
            elif isinstance(s, Assign):
                if s.name not in env:
                    raise SealError(f"runtime: undefined variable {s.name}")
                env[s.name] = self.eval(s.expr, env)
            elif isinstance(s, IndexAssign):
                arr = self.eval(s.array, env)
                idx = self.eval(s.index, env)
                val = self.eval(s.value, env)
                if not isinstance(arr, list):
                    raise SealError("runtime: indexing non-array")
                if not isinstance(idx, int):
                    raise SealError("runtime: array index must be integer")
                if idx < 0 or idx >= len(arr):
                    raise SealError(f"runtime: array index {idx} out of bounds")
                arr[idx] = val
            elif isinstance(s, FieldAssign):
                obj = self.eval(s.object, env)
                val = self.eval(s.value, env)
                if not isinstance(obj, dict) or "__struct__" not in obj:
                    raise SealError("runtime: field assignment on non-struct")
                if s.name not in obj:
                    raise SealError(f"runtime: struct has no field {s.name!r}")
                obj[s.name] = val
            elif isinstance(s, Print):
                v = self.eval(s.expr, env)
                if isinstance(v, dict) and "__struct__" in v:
                    fields = {k: val for k, val in v.items() if k != "__struct__"}
                    print(f"{v['__struct__']}{fields}")
                elif isinstance(v, dict) and "__enum__" in v:
                    if v.get("payload") is not None:
                        print(f"{v['__enum__']}.{v['variant']}({v['payload']!r})")
                    else:
                        print(f"{v['__enum__']}.{v['variant']}")
                elif isinstance(v, tuple):
                    print("(" + ", ".join(repr(x) for x in v) + ")")
                elif isinstance(v, bool):
                    # Match the native backend (seal_print_bool): the
                    # language spells booleans true/false, not True/False.
                    print("true" if v else "false")
                elif v is None:
                    print("()")
                else:
                    print(v)
            elif isinstance(s, Return):
                raise ReturnSignal(None if s.expr is None else self.eval(s.expr, env))
            elif isinstance(s, If):
                branch = s.then_body if self.eval(s.condition, env) else s.else_body
                self.exec_body(branch, env)
            elif isinstance(s, While):
                while self.eval(s.condition, env):
                    try:
                        self.exec_body(s.body, env)
                    except BreakSignal:
                        break
                    except ContinueSignal:
                        continue
            elif isinstance(s, For):
                iterable = self.eval(s.iterable, env)
                if isinstance(iterable, dict) and iterable.get("__map__"):
                    items = list(iterable["data"].keys())
                elif isinstance(iterable, dict) and iterable.get("__set__"):
                    items = list(iterable["data"])
                elif isinstance(iterable, dict) and iterable.get("__buf__"):
                    items = list(iterable["data"])
                elif isinstance(iterable, list):
                    items = iterable
                else:
                    raise SealError("runtime: for-loop requires array, range, map, set, or vector")
                for item in items:
                    env[s.var] = item
                    try:
                        self.exec_body(s.body, env)
                    except BreakSignal:
                        break
                    except ContinueSignal:
                        continue
            elif isinstance(s, Break):
                raise BreakSignal()
            elif isinstance(s, Continue):
                raise ContinueSignal()
            elif isinstance(s, FnDecl):
                self.local_funcs[s.function.name] = s.function
            elif isinstance(s, Unsafe):
                self.exec_body(s.body, env)
            elif isinstance(s, Match):
                val = self.eval(s.expr, env)
                if not (isinstance(val, dict) and "__enum__" in val):
                    raise SealError("runtime: match requires an enum value")
                matched = False
                for arm in s.arms:
                    if arm.variant == val["variant"]:
                        if arm.binding is not None:
                            env[arm.binding] = val.get("payload")
                        self.exec_body(arm.body, env)
                        matched = True
                        break
                if not matched:
                    raise SealError(f"runtime: non-exhaustive match for {val['variant']}")
            elif isinstance(s, ExprStmt):
                self.eval(s.expr, env)
