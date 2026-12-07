"""Static checker for Skynet v0.1.

Type-checks a program ahead of time, without running it: the checker
infers types (parameters from call sites and uses, returns from `return`
statements, locals from initializers) and reports inconsistent programs
-- type mismatches, undefined names, wrong arity, bad conditions, and
the like -- with source locations.

The inference core lives here, in `TypeChecker`, and is shared with the
C backend (`skynet.codegen._CodeGenerator` subclasses it): anything the
checker rejects, codegen rejects too, and anything codegen v2 learns to
lower, the checker learns to accept. The checker is the ahead-of-time
face of that core; codegen adds emission on top.

Types are the scalar core plus opaque container/function/module types:
"i64", "f64", "bool", "str", "unit", "list", "map", "result", "fn",
"module". Container element types are NOT tracked -- a list is a list
-- so element mismatches are runtime faults, not static errors. Unknown
types (None) mean "not yet inferred"; they never produce an error.

Usage::

    from skynet.checker import check_source
    result = check_source(open("hello.sky").read(), "hello.sky")
    for issue in result.issues:
        print(issue.format())

CLI: `python -m skynet check <file.sky>...` (exit 0 when clean, 1 when
any file has issues). Unlike the interpreter, the checker reports as
many issues as it can find: one per top-level unit, deduplicated.
"""

from __future__ import annotations

import dataclasses
import sys
from dataclasses import dataclass
from pathlib import Path

from skynet.ast import (
    Assign,
    Binary,
    Block,
    BoolLit,
    Break,
    Call,
    Continue,
    ExprStmt,
    FloatLit,
    FnExpr,
    FnStmt,
    For,
    If,
    Import,
    Index,
    IntLit,
    Let,
    ListLit,
    MapLit,
    Member,
    Name,
    Node,
    OkLit,
    ErrLit,
    Program,
    Return,
    StrLit,
    TryOp,
    Unary,
    UnitLit,
    While,
)
from skynet.errors import SkynetError
from skynet.lexer import is_identifier as _is_identifier
from skynet.parser import parse_source

__all__ = [
    "CheckError",
    "CheckIssue",
    "CheckResult",
    "TypeChecker",
    "check_file",
    "check_source",
]


class CheckError(SkynetError):
    """A static error: the program is inconsistent or unsupported."""


@dataclass(frozen=True, slots=True)
class CheckIssue:
    """One reported problem, with its source location.

    `code` is the shared-diagnostic code (see parity/DIAGNOSTICS.md);
    the checker reports SKY1000 (generic static-check failure) when
    the underlying error carries no finer-grained code.
    """

    message: str
    line: int
    column: int
    filename: str
    code: str = "SKY1000"

    @classmethod
    def from_error(cls, err: SkynetError, filename: str) -> "CheckIssue":
        return cls(
            message=err.message,
            line=err.line if err.line is not None else 1,
            column=err.column if err.column is not None else 1,
            filename=err.filename or filename,
            code=getattr(err, "code", None) or "SKY1000",
        )

    def format(self) -> str:
        """Shared CIOS diagnostic shape: file:line:col: CODE: message."""
        return f"{self.filename}:{self.line}:{self.column}: {self.code}: {self.message}"


@dataclass(slots=True)
class CheckResult:
    """The outcome of checking one file."""

    issues: list[CheckIssue]

    @property
    def ok(self) -> bool:
        return not self.issues


# Types: "i64", "f64", "bool", "str", "unit", "list", "map", "result",
# "fn", "module"; None means "unknown" (not yet inferred).
INT64_MAX = 2**63 - 1

# Builtins the interpreter provides.
_BUILTINS = {
    "print", "range", "str", "int", "float", "len", "push", "pop",
    "keys", "has", "get", "typeof", "is_ok", "is_err", "unwrap",
    "unwrap_err", "assert",
}

# Interpreter-only stdlib modules: the static backends reject these
# imports because they need the host (files, shell, LLM). File imports
# are supported; stdlib imports are not.
_STDLIB_MODULES = {"fs", "ai", "hash", "proc", "linalg", "fixed"}

# Stdlib members the static backends lower to host hooks (job #2552,
# first slice: fs.exists). Each entry is (params, param types, return
# type). Importing one of these modules is allowed; only the listed
# members may be used, and anything else in the module is rejected.
# The C backend emits a native module whose functions call the host
# (`sky_vfs_exists`); the host enforces the path policy (write root,
# secret names, protected prefixes), as the interpreter's fs module does.
_NATIVE_MODULES: dict[str, dict[str, tuple[tuple[str, ...], tuple[str, ...], str]]] = {
    "fs": {
        "exists": (("path",), ("str",), "result"),
        "read_text": (("path",), ("str",), "result"),
        "write_text": (("path", "content"), ("str", "str"), "result"),
    },
}


@dataclass(slots=True)
class _ModuleInfo:
    """What a checked file import exposes to its importer.

    `bindings`: top-level `let` names -> (inferred type or None, mutable).
    `functions`: top-level `fn` names -> (param names, param types, ret).
    `modules`: re-exported import aliases -> the imported module's info.
    `may_return_result`: top-level `fn` names whose bodies contain `?`
    (they can return a Result even when their value returns are not).
    `path`: the module file, resolved; `source_name`: how it was imported.
    `checker`: the module's own checker (its program and inferred
    tables), for backends that emit the module's code.
    """

    path: Path
    source_name: str
    bindings: dict[str, tuple[str | None, bool]]
    functions: dict[str, tuple[list[str], list[str | None], str | None]]
    modules: dict[str, "_ModuleInfo"]
    may_return_result: frozenset[str] = frozenset()
    checker: "TypeChecker | None" = None


def _display_path(path: Path) -> str:
    """A path as the interpreter shows it: relative to the working
    directory when possible, else absolute. Mirrors
    `skynet.evaluator._display_path`."""
    resolved = path.resolve()
    try:
        return resolved.relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return resolved.as_posix()


def _iter_nodes(node: Node):
    """Yield a node and all its descendant AST nodes (depth-first)."""
    yield node
    if dataclasses.is_dataclass(node):
        for field in dataclasses.fields(node):
            value = getattr(node, field.name)
            if isinstance(value, Node):
                yield from _iter_nodes(value)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, Node):
                        yield from _iter_nodes(item)



def _body_matches(node: Node, pred) -> bool:
    """True if `node` contains a node matching `pred`, outside any
    nested function (a nested function's body is its own)."""
    if pred(node):
        return True
    if isinstance(node, (FnExpr, FnStmt)):
        return False
    if dataclasses.is_dataclass(node):
        for field in dataclasses.fields(node):
            if _value_matches(getattr(node, field.name), pred):
                return True
    return False


def _value_matches(value: object, pred) -> bool:
    if isinstance(value, Node):
        return _body_matches(value, pred)
    if isinstance(value, (list, tuple)):
        return any(_value_matches(item, pred) for item in value)
    return False


def _has_value_return(stmt: FnStmt) -> bool:
    """True if the function body contains a `return <expr>;`."""
    return _body_matches(
        stmt.body, lambda n: isinstance(n, Return) and n.expr is not None
    )


def _body_has_try(body: Block) -> bool:
    """True if the body contains `?` outside any nested function."""
    return _body_matches(body, lambda n: isinstance(n, TryOp))



class _Scope:
    """A lexical scope chain (mirrors skynet.env.Env, types instead of values)."""

    def __init__(self) -> None:
        self.frames: list[dict[str, tuple[str | None, bool]]] = [{}]

    def push(self) -> None:
        self.frames.append({})

    def pop(self) -> None:
        self.frames.pop()

    def define(
        self, name: str, ty: str | None, mutable: bool, node: Node, filename: str
    ) -> None:
        frame = self.frames[-1]
        if name in frame:
            raise CheckError(
                f"name '{name}' is already defined in this scope",
                node.line,
                node.column,
                filename,
            )
        frame[name] = (ty, mutable)

    def lookup(self, name: str) -> tuple[str | None, bool] | None:
        for frame in reversed(self.frames):
            if name in frame:
                return frame[name]
        return None

    def set_type(self, name: str, ty: str, node: Node, filename: str) -> bool:
        """Constrain a local binding to a type. True if it changed."""
        for frame in reversed(self.frames):
            if name in frame:
                old_ty, mutable = frame[name]
                if old_ty is None:
                    frame[name] = (ty, mutable)
                    return True
                if old_ty != ty:
                    raise CheckError(
                        f"name '{name}' is used as both {old_ty} and {ty}",
                        node.line,
                        node.column,
                        filename,
                    )
                return False
        return False




class TypeChecker:
    """Infers types and rejects inconsistent programs.

    Shared by `skynet check` (collect mode: record issues instead of
    raising) and the C backend (raise mode: first error aborts). The
    inference follows the interpreter: arithmetic needs matching operand
    types (no int/float mixing), `and`/`or`/`not` and conditions need
    bools, `==` needs matching types, and assignments keep the
    variable's type.
    """

    def __init__(
        self,
        program: Program,
        filename: str,
        collect: bool = False,
        base_dir: str | Path | None = None,
        module_cache: dict[Path, _ModuleInfo] | None = None,
        loading: set[Path] | None = None,
    ) -> None:
        self.program = program
        self.filename = filename
        self._collect = collect
        # Directory relative imports resolve against: the importing
        # file's directory when it has one, else the working directory.
        if base_dir is None:
            parent = Path(filename).parent
            base_dir = parent if str(parent) else Path(".")
        self.base_dir = Path(base_dir)
        # Imported modules, shared with nested checkers: one load per
        # resolved path, so a module imported twice is checked once.
        self._module_cache: dict[Path, _ModuleInfo] = (
            module_cache if module_cache is not None else {}
        )
        self._loading: set[Path] = loading if loading is not None else set()
        # Import aliases visible in this file: alias -> module info.
        self.module_aliases: dict[str, _ModuleInfo] = {}
        # Native stdlib aliases (lowered to host hooks): alias -> module.
        self.native_aliases: dict[str, str] = {}
        self.fns: dict[str, FnStmt] = {}
        self.fn_order: list[str] = []
        # Param lists for named functions AND closures (keyed by the
        # closure's synthetic "<fn at L:C>" name); used by _constrain_name.
        self._fn_params: dict[str, list[str]] = {}
        self.top_lets: list[Let] = []
        self.top_types: dict[str, str | None] = {}
        self.top_mutable: dict[str, bool] = {}
        self.param_types: dict[tuple[str, str], str | None] = {}
        self.ret_types: dict[str, str | None] = {}
        self._changed = False
        # Top-level lets visible to the current walk (all of them inside
        # function bodies; only the ones defined so far at the top level).
        self._top_defined: set[str] = set()
        self._current_fn: str | None = None
        # Lets whose initializer is currently being inferred: (name, fn
        # key of the scope being defined in). A reference from a closure
        # in the initializer resolves (the interpreter binds it before
        # the closure can run); a direct reference is undefined.
        self._pending: list[tuple[str, str | None]] = []
        # Collect mode (`skynet check`): errors are recorded here instead
        # of raising, one per top-level unit; poisoned functions are
        # skipped in later fixpoint iterations.
        self._issues: list[CheckIssue] = []
        self._seen_issues: set[tuple[str, int, int]] = set()
        self._poisoned: set[str] = set()
        # Top-level fns that may return a Result via `?` propagation
        # (their value returns may be some other type). Syntactic, so
        # it is available before the fixpoint runs.
        self._may_return_result: set[str] = set()
        self._collect_top_level()
        self._collect_may_return_result()

    @property
    def issues(self) -> list[CheckIssue]:
        """Issues recorded so far (collect mode only)."""
        return list(self._issues)

    def check(self) -> list[CheckIssue]:
        """Run inference and return the recorded issues (collect mode)."""
        self._infer()
        return self.issues

    def _record(self, err: CheckError) -> None:
        key = (err.message, err.line or 1, err.column or 1)
        if key in self._seen_issues:
            return
        self._seen_issues.add(key)
        self._issues.append(CheckIssue.from_error(err, self.filename))

    # ---------- collection ----------

    def _collect_top_level(self) -> None:
        for stmt in self.program.statements:
            if isinstance(stmt, FnStmt):
                if stmt.name in self.fns:
                    raise CheckError(
                        f"function '{stmt.name}' is already defined",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                if stmt.name in self.top_types:
                    raise CheckError(
                        f"name '{stmt.name}' is both a variable and a function",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                self.fns[stmt.name] = stmt
                self.fn_order.append(stmt.name)
                self.ret_types[stmt.name] = None
                self._fn_params[stmt.name] = list(stmt.params)
                for param in stmt.params:
                    self.param_types[(stmt.name, param)] = None
            elif isinstance(stmt, Let):
                if stmt.name in self.top_types:
                    raise CheckError(
                        f"name '{stmt.name}' is already defined in this scope",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                if stmt.name in self.fns:
                    raise CheckError(
                        f"name '{stmt.name}' is both a variable and a function",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                if stmt.name in self.module_aliases or stmt.name in self.native_aliases:
                    raise CheckError(
                        f"name '{stmt.name}' is both a variable and a module",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                self.top_lets.append(stmt)
                self.top_types[stmt.name] = None
                self.top_mutable[stmt.name] = stmt.mutable
            elif isinstance(stmt, Import):
                self._load_import(stmt)

    # ---------- imports ----------

    def _load_import(self, stmt: Import) -> None:
        """Load a file import: parse, check, and register its alias."""
        # The default alias is the file stem, as in the interpreter
        # (`import "lib/math.sky";` binds `math`).
        alias = stmt.alias or Path(stmt.path).stem
        if not _is_identifier(alias):
            raise CheckError(
                f"import name '{alias}' is not an identifier; "
                "use import ... as name",
                stmt.line,
                stmt.column,
                self.filename,
            )
        if alias in self.module_aliases or alias in self.native_aliases:
            raise CheckError(
                f"module '{alias}' is already imported",
                stmt.line,
                stmt.column,
                self.filename,
            )
        if alias in self.top_types or alias in self.fns:
            raise CheckError(
                f"name '{alias}' is both a module and a "
                f"{'variable' if alias in self.top_types else 'function'}",
                stmt.line,
                stmt.column,
                self.filename,
            )
        if stmt.path in _NATIVE_MODULES:
            self.native_aliases[alias] = stmt.path
            return
        if stmt.path in _STDLIB_MODULES:
            raise CheckError(
                f"stdlib module '{stmt.path}' is not supported by the "
                "static backend (interpreter-only)",
                stmt.line,
                stmt.column,
                self.filename,
            )
        path = (self.base_dir / stmt.path).resolve()
        if not path.is_file():
            raise CheckError(
                f"cannot import '{stmt.path}': file not found",
                stmt.line,
                stmt.column,
                self.filename,
            )
        info = self._load_module(path, stmt)
        self.module_aliases[alias] = info

    def _load_module(self, path: Path, node: Node) -> _ModuleInfo:
        """Check one module file (cached; rejects circular imports)."""
        if path in self._module_cache:
            return self._module_cache[path]
        if path in self._loading:
            raise CheckError(
                f"circular import of '{path.name}'",
                node.line,
                node.column,
                self.filename,
            )
        self._loading.add(path)
        try:
            source = path.read_text(encoding="utf-8")
        except OSError as exc:
            self._loading.discard(path)
            raise CheckError(
                f"cannot import '{path.name}': {exc.strerror or exc}",
                node.line,
                node.column,
                self.filename,
            ) from exc
        # Module filenames are displayed relative to the working
        # directory when possible, exactly as the interpreter shows them.
        display = _display_path(path)
        try:
            module_program = parse_source(source, display)
        except SkynetError as exc:
            self._loading.discard(path)
            raise CheckError(exc.message, exc.line, exc.column, exc.filename) from exc
        checker = TypeChecker(
            module_program,
            display,
            collect=False,
            base_dir=path.parent,
            module_cache=self._module_cache,
            loading=self._loading,
        )
        try:
            checker._infer()
        finally:
            self._loading.discard(path)
        info = _ModuleInfo(
            path=path,
            source_name=path.name,
            bindings={
                name: (checker.top_types[name], checker.top_mutable[name])
                for name in checker.top_types
            },
            functions={
                name: (
                    list(checker.fns[name].params),
                    [checker.param_types[(name, p)] for p in checker.fns[name].params],
                    checker.ret_types[name],
                )
                for name in checker.fn_order
            },
            modules=dict(checker.module_aliases),
            may_return_result=frozenset(checker._may_return_result),
            checker=checker,
        )
        self._module_cache[path] = info
        return info

    def _module_of(self, name: str, scope: "_Scope") -> _ModuleInfo | None:
        """The module an unshadowed alias name refers to, or None."""
        if scope.lookup(name) is not None or name in self._top_defined:
            return None
        return self.module_aliases.get(name)

    def _native_of(self, name: str, scope: _Scope) -> str | None:
        """The native stdlib module an unshadowed alias refers to, or None."""
        if scope.lookup(name) is not None or name in self._top_defined:
            return None
        return self.native_aliases.get(name)

    def _native_member(self, alias: str, module: str, node: Member):
        table = _NATIVE_MODULES[module]
        if node.name not in table:
            raise CheckError(
                f"stdlib member '{module}.{node.name}' is not supported by the "
                "static backend (interpreter-only)",
                node.line,
                node.column,
                self.filename,
            )
        return table[node.name]

    def _collect_may_return_result(self) -> None:
        for name in self.fn_order:
            if _body_has_try(self.fns[name].body):
                self._may_return_result.add(name)

    # ---------- type inference (fixpoint) ----------

    def _infer(self) -> None:
        self._fixpoint()
        if self._issues:
            # Collect mode: errors are already recorded; defaulting unknown
            # types now would only add cascading errors.
            return
        # Anything still unknown defaults to i64 (a parameter never used in
        # a typed context); re-run once so dependent types resolve, and so
        # the checks below fire with concrete types.
        for key in self.param_types:
            if self.param_types[key] is None:
                self.param_types[key] = "i64"
        for name in self.fn_order:
            if self.ret_types[name] is None:
                # No value return anywhere: the function returns unit,
                # like the interpreter (bare `return` / falling off the end).
                if not _has_value_return(self.fns[name]):
                    self.ret_types[name] = "unit"
                elif name not in self._may_return_result:
                    self.ret_types[name] = "i64"
                # Else the value returns are all `?` payloads (unknown
                # type) and the function may also return a Result:
                # leave the return type unknown rather than guessing.
        for name in self.top_types:
            if self.top_types[name] is None:
                self.top_types[name] = "i64"
        self._fixpoint()

    def _fixpoint(self) -> None:
        for _ in range(10):
            self._changed = False
            for name in self.fn_order:
                if name in self._poisoned:
                    continue
                if self._collect:
                    try:
                        self._infer_fn(name)
                    except CheckError as err:
                        self._record(err)
                        self._poisoned.add(name)
                        # Don't let a half-inferred signature cascade into
                        # callers: unknown types produce no further errors.
                        self.ret_types[name] = None
                        for param in self.fns[name].params:
                            self.param_types[(name, param)] = None
                else:
                    self._infer_fn(name)
            self._infer_top_level()
            if not self._changed:
                return

    def _infer_fn(self, name: str) -> None:
        stmt = self.fns[name]
        self._current_fn = name
        self._top_defined = set(self.top_types)
        scope = _Scope()
        for param in stmt.params:
            scope.define(
                param, self.param_types[(name, param)], False, stmt, self.filename
            )
        self._infer_block(stmt.body, scope, name)

    def _infer_top_level(self) -> None:
        self._current_fn = None
        self._top_defined = set()
        scope = _Scope()
        for stmt in self.program.statements:
            if isinstance(stmt, FnStmt):
                continue
            if self._collect:
                try:
                    self._infer_top_level_stmt(stmt, scope)
                except CheckError as err:
                    self._record(err)
                    if isinstance(stmt, Let):
                        # Keep the name visible (unknown type) so later
                        # statements don't cascade "undefined name".
                        self._top_defined.add(stmt.name)
            else:
                self._infer_top_level_stmt(stmt, scope)

    def _pending_in_closure(self, name: str) -> bool:
        """True if `name` is a let being initialized in an enclosing fn."""
        for pending_name, pending_fn in reversed(self._pending):
            if pending_name == name:
                return pending_fn != self._current_fn
        return False

    def _infer_top_level_stmt(self, stmt: Node, scope: _Scope) -> None:
        if isinstance(stmt, Let):
            self._pending.append((stmt.name, None))
            try:
                ty = self._infer_expr(stmt.expr, scope)
            finally:
                self._pending.pop()
            self._set_top_type(stmt.name, ty, stmt)
            self._top_defined.add(stmt.name)
        elif isinstance(stmt, Import):
            pass  # Loaded and registered by _collect_top_level.
        else:
            self._infer_stmt(stmt, scope, None)

    def _infer_block(self, block: Block, scope: _Scope, fn: str | None) -> None:
        scope.push()
        try:
            for stmt in block.statements:
                self._infer_stmt(stmt, scope, fn)
        finally:
            scope.pop()

    def _infer_stmt(self, stmt: Node, scope: _Scope, fn: str | None) -> None:
        if isinstance(stmt, ExprStmt):
            self._infer_expr(stmt.expr, scope)
        elif isinstance(stmt, Let):
            self._pending.append((stmt.name, fn))
            try:
                ty = self._infer_expr(stmt.expr, scope)
            finally:
                self._pending.pop()
            scope.define(stmt.name, ty, stmt.mutable, stmt, self.filename)
        elif isinstance(stmt, Assign):
            if isinstance(stmt.target, Name):
                found = self._lookup(stmt.target.name, scope)
                if found is None:
                    raise CheckError(
                        f"undefined name '{stmt.target.name}'",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                _ty, mutable = found
                if not mutable:
                    raise CheckError(
                        f"cannot assign to immutable binding '{stmt.target.name}'",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
                value_ty = self._infer_expr(stmt.expr, scope)
                if _ty is not None and value_ty is not None and _ty != value_ty:
                    raise CheckError(
                        f"cannot assign {value_ty} to '{stmt.target.name}' "
                        f"of type {_ty}",
                        stmt.line,
                        stmt.column,
                        self.filename,
                    )
            elif isinstance(stmt.target, Index):
                # Index assignment mutates the container, so no
                # mutability check on the binding (the interpreter
                # allows `let xs = [1]; xs[0] = 2;`).
                self._infer_index_target(stmt.target, scope)
                self._infer_expr(stmt.expr, scope)
            else:
                raise CheckError(
                    "invalid assignment target",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
        elif isinstance(stmt, Return):
            if fn is None:
                raise CheckError(
                    "return outside of a function",
                    stmt.line,
                    stmt.column,
                    self.filename,
                )
            if stmt.expr is not None:
                ty = self._infer_expr(stmt.expr, scope)
                if ty is not None:
                    self._unify_ret(fn, ty, stmt)
            # A bare `return` does not constrain the return type (as in
            # v1): it returns unit at runtime, and a function mixing bare
            # and value returns faults at runtime if the caller uses the
            # value -- matching the interpreter.
        elif isinstance(stmt, If):
            self._infer_condition(stmt.cond, scope)
            self._infer_block(stmt.then_branch, scope, fn)
            if isinstance(stmt.else_branch, If):
                self._infer_stmt(stmt.else_branch, scope, fn)
            elif isinstance(stmt.else_branch, Block):
                self._infer_block(stmt.else_branch, scope, fn)
        elif isinstance(stmt, While):
            self._infer_condition(stmt.cond, scope)
            self._infer_block(stmt.body, scope, fn)
        elif isinstance(stmt, For):
            self._infer_for(stmt, scope, fn)
        elif isinstance(stmt, (Break, Continue)):
            pass
        elif isinstance(stmt, Block):
            self._infer_block(stmt, scope, fn)
        elif isinstance(stmt, FnStmt):
            # Nested function: desugared to `let name = fn(...) {...}`.
            # The name is defined before the body is checked so the
            # function can call itself.
            scope.define(stmt.name, "fn", False, stmt, self.filename)
            self._infer_fn_expr(
                FnExpr(
                    line=stmt.line,
                    column=stmt.column,
                    params=stmt.params,
                    body=stmt.body,
                ),
                scope,
            )
        elif isinstance(stmt, Import):
            pass  # Top-level imports are loaded by _collect_top_level;
            # the parser forbids imports inside blocks.
        else:
            raise CheckError(
                f"unsupported statement {type(stmt).__name__}",
                stmt.line,
                stmt.column,
                self.filename,
            )

    def _infer_condition(self, cond: Node, scope: _Scope) -> None:
        ty = self._infer_expr(cond, scope)
        if ty is None:
            return
        if ty != "bool":
            raise CheckError(
                f"condition must be bool, got {ty}",
                cond.line,
                cond.column,
                self.filename,
            )

    def _infer_for(self, stmt: For, scope: _Scope, fn: str | None) -> None:
        iterable = stmt.iterable
        if (
            isinstance(iterable, Call)
            and isinstance(iterable.callee, Name)
            and iterable.callee.name == "range"
            and self._lookup("range", scope) is None
            and "range" not in self.fns
        ):
            # `range(...)` iterates ints; the call itself is checked by
            # _infer_call (arity + int args).
            self._infer_expr(iterable, scope)
            var_ty: str | None = "i64"
        else:
            ty = self._infer_expr(iterable, scope)
            if ty == "str":
                var_ty = "str"
            elif ty in ("list", "map", None):
                # Element/key types are not tracked.
                var_ty = None
            else:
                raise CheckError(
                    f"for-in expects a list, string, or map, got {ty}",
                    iterable.line,
                    iterable.column,
                    self.filename,
                )
        scope.push()
        try:
            scope.define(stmt.name, var_ty, False, stmt, self.filename)
            self._infer_block(stmt.body, scope, fn)
        finally:
            scope.pop()

    def _infer_index_target(self, node: Index, scope: _Scope) -> None:
        """Check `container[index] = ...`: container and index types."""
        container_ty = self._infer_expr(node.object, scope)
        index_ty = self._infer_expr(node.index, scope)
        if container_ty == "str":
            raise CheckError(
                "cannot assign into a string (strings are immutable)",
                node.line,
                node.column,
                self.filename,
            )
        if container_ty == "list":
            if index_ty is not None and index_ty != "i64":
                raise CheckError(
                    f"list index must be int, got {index_ty}",
                    node.index.line,
                    node.index.column,
                    self.filename,
                )
        elif container_ty == "map":
            if index_ty is not None and index_ty not in ("i64", "bool", "str"):
                raise CheckError(
                    f"map key must be int, bool, or str, got {index_ty}",
                    node.index.line,
                    node.index.column,
                    self.filename,
                )
        elif container_ty is None:
            # Unknown container: the index must still be a plausible
            # key/index type (no container accepts floats or values).
            if index_ty is not None and index_ty not in ("i64", "bool", "str"):
                raise CheckError(
                    f"index must be int, bool, or str, got {index_ty}",
                    node.index.line,
                    node.index.column,
                    self.filename,
                )
        elif container_ty not in ("list", "map"):
            raise CheckError(
                f"cannot index {container_ty}",
                node.object.line,
                node.object.column,
                self.filename,
            )

    def _lookup(
        self, name: str, scope: _Scope
    ) -> tuple[str | None, bool] | None:
        found = scope.lookup(name)
        if found is not None:
            return found
        if name in self.top_types and name in self._top_defined:
            return (self.top_types[name], self.top_mutable[name])
        if name in self.module_aliases or name in self.native_aliases:
            return ("module", False)
        return None

    def _constrain_name(
        self, node: Node, ty: str, scope: _Scope
    ) -> None:
        """Constrain an unknown Name binding to a type (no-op if known)."""
        if not isinstance(node, Name):
            return
        if self._current_fn is not None and node.name in self._fn_params.get(
            self._current_fn, []
        ):
            key = (self._current_fn, node.name)
            old = self.param_types[key]
            if old is None:
                self.param_types[key] = ty
                self._changed = True
            elif old != ty:
                raise CheckError(
                    f"name '{node.name}' is used as both {old} and {ty}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return
        if scope.lookup(node.name) is not None:
            scope.set_type(node.name, ty, node, self.filename)
            return
        if node.name in self.top_types and node.name in self._top_defined:
            old = self.top_types[node.name]
            if old is None:
                self.top_types[node.name] = ty
                self._changed = True
            elif old != ty:
                raise CheckError(
                    f"name '{node.name}' is used as both {old} and {ty}",
                    node.line,
                    node.column,
                    self.filename,
                )

    def _set_top_type(self, name: str, ty: str | None, node: Node) -> None:
        if ty is None:
            return
        old = self.top_types[name]
        if old is None:
            self.top_types[name] = ty
            self._changed = True
        elif old != ty:
            raise CheckError(
                f"name '{name}' is used as both {old} and {ty}",
                node.line,
                node.column,
                self.filename,
            )

    def _unify_ret(self, fn: str, ty: str, node: Node) -> None:
        old = self.ret_types[fn]
        if old is None:
            self.ret_types[fn] = ty
            self._changed = True
        elif old != ty:
            raise CheckError(
                f"function '{fn}' returns both {old} and {ty}",
                node.line,
                node.column,
                self.filename,
            )

    def _infer_expr(self, node: Node, scope: _Scope) -> str | None:
        if isinstance(node, IntLit):
            if node.value > INT64_MAX:
                raise CheckError(
                    f"integer literal {node.value} is out of int64 range",
                    node.line,
                    node.column,
                    self.filename,
                )
            return "i64"
        if isinstance(node, FloatLit):
            return "f64"
        if isinstance(node, StrLit):
            return "str"
        if isinstance(node, BoolLit):
            return "bool"
        if isinstance(node, UnitLit):
            return "unit"
        if isinstance(node, Name):
            found = self._lookup(node.name, scope)
            if found is not None:
                return found[0]
            if node.name in self.fns:
                # A top-level function used as a value (a closure).
                return "fn"
            if node.name in _BUILTINS:
                return "fn"
            if self._pending_in_closure(node.name):
                # A let being initialized, referenced from a closure in
                # its own initializer (`let f = fn() { f(); };`): the
                # interpreter resolves it at call time.
                return None
            raise CheckError(
                f"undefined name '{node.name}'",
                node.line,
                node.column,
                self.filename,
            )
        if isinstance(node, Unary):
            if node.op == "-":
                if isinstance(node.expr, IntLit):
                    if node.expr.value > 2**63:
                        raise CheckError(
                            f"integer literal -{node.expr.value} is out of int64 range",
                            node.line,
                            node.column,
                            self.filename,
                        )
                    return "i64"
                ty = self._infer_expr(node.expr, scope)
                if ty is None:
                    return None
                if ty not in ("i64", "f64"):
                    raise CheckError(
                        f"unary '-' expects int or float, got {ty}",
                        node.line,
                        node.column,
                        self.filename,
                    )
                return ty
            if node.op == "not":
                self._constrain_name(node.expr, "bool", scope)
                ty = self._infer_expr(node.expr, scope)
                if ty is None:
                    return "bool"
                if ty != "bool":
                    raise CheckError(
                        f"'not' expects bool, got {ty}",
                        node.line,
                        node.column,
                        self.filename,
                    )
                return "bool"
            raise CheckError(
                f"unsupported unary operator '{node.op}'",
                node.line,
                node.column,
                self.filename,
            )
        if isinstance(node, Binary):
            return self._infer_binary(node, scope)
        if isinstance(node, Call):
            return self._infer_call(node, scope)
        if isinstance(node, ListLit):
            for item in node.elements:
                self._infer_expr(item, scope)
            return "list"
        if isinstance(node, MapLit):
            for key, value in node.entries:
                key_ty = self._infer_expr(key, scope)
                if key_ty is not None and key_ty not in ("i64", "bool", "str"):
                    raise CheckError(
                        f"map key must be int, bool, or str, got {key_ty}",
                        key.line,
                        key.column,
                        self.filename,
                    )
                self._infer_expr(value, scope)
            return "map"
        if isinstance(node, FnExpr):
            return self._infer_fn_expr(node, scope)
        if isinstance(node, OkLit):
            self._infer_expr(node.expr, scope)
            return "result"
        if isinstance(node, ErrLit):
            payload_ty = self._infer_expr(node.expr, scope)
            if payload_ty is not None and payload_ty != "str":
                raise CheckError(
                    f"Err() expects a str, got {payload_ty}",
                    node.expr.line,
                    node.expr.column,
                    self.filename,
                )
            return "result"
        if isinstance(node, TryOp):
            if self._current_fn is None:
                raise CheckError(
                    "'?' outside of a function",
                    node.line,
                    node.column,
                    self.filename,
                )
            ty = self._infer_expr(node.expr, scope)
            if ty is not None and ty != "result":
                # A call to a function that propagates `?` may return
                # a Result even when its value returns are not Results.
                if not self._operand_may_be_result(node.expr, scope):
                    raise CheckError(
                        f"'?' expects a result, got {ty}",
                        node.expr.line,
                        node.expr.column,
                        self.filename,
                    )
            return None
        if isinstance(node, Index):
            return self._infer_index(node, scope)
        if isinstance(node, Member):
            return self._infer_member(node, scope)
        raise CheckError(
            f"unsupported expression {type(node).__name__}",
            node.line,
            node.column,
            self.filename,
        )

    def _operand_may_be_result(self, node: Node, scope: _Scope) -> bool:
        """True if a call operand may return a Result via `?`."""
        if not isinstance(node, Call):
            return False
        callee = node.callee
        if isinstance(callee, Name):
            if (
                callee.name in self.fns
                and callee.name in self._may_return_result
                and self._lookup(callee.name, scope) is None
            ):
                return True
            return False
        if isinstance(callee, Member) and isinstance(callee.object, Name):
            info = self._module_of(callee.object.name, scope)
            if info is not None and callee.name in info.may_return_result:
                return True
        return False

    def _infer_index(self, node: Index, scope: _Scope) -> str | None:
        container_ty = self._infer_expr(node.object, scope)
        index_ty = self._infer_expr(node.index, scope)
        if container_ty == "list":
            if index_ty is not None and index_ty != "i64":
                raise CheckError(
                    f"list index must be int, got {index_ty}",
                    node.index.line,
                    node.index.column,
                    self.filename,
                )
            return None
        if container_ty == "str":
            if index_ty is not None and index_ty != "i64":
                raise CheckError(
                    f"string index must be int, got {index_ty}",
                    node.index.line,
                    node.index.column,
                    self.filename,
                )
            return "str"
        if container_ty == "map":
            if index_ty is not None and index_ty not in ("i64", "bool", "str"):
                raise CheckError(
                    f"map key must be int, bool, or str, got {index_ty}",
                    node.index.line,
                    node.index.column,
                    self.filename,
                )
            return None
        if container_ty is None:
            if index_ty is not None and index_ty not in ("i64", "bool", "str"):
                raise CheckError(
                    f"index must be int, bool, or str, got {index_ty}",
                    node.index.line,
                    node.index.column,
                    self.filename,
                )
            return None
        raise CheckError(
            f"cannot index {container_ty}",
            node.object.line,
            node.object.column,
            self.filename,
        )

    def _infer_member(self, node: Member, scope: _Scope) -> str | None:
        if isinstance(node.object, Name):
            native = self._native_of(node.object.name, scope)
            if native is not None:
                self._native_member(node.object.name, native, node)
                return "fn"
            info = self._module_of(node.object.name, scope)
            if info is not None:
                if node.name in info.functions:
                    return "fn"
                if node.name in info.bindings:
                    return info.bindings[node.name][0]
                if node.name in info.modules:
                    return "module"
                raise CheckError(
                    f"module '{node.object.name}' has no binding '{node.name}'",
                    node.line,
                    node.column,
                    self.filename,
                )
        ty = self._infer_expr(node.object, scope)
        if ty is None or ty == "module":
            # A module value held in a variable: the member is unknown.
            return None
        raise CheckError(
            f"member access expects a module, got {ty}",
            node.object.line,
            node.object.column,
            self.filename,
        )

    def _infer_binary(self, node: Binary, scope: _Scope) -> str | None:
        if node.op in ("and", "or"):
            self._constrain_name(node.left, "bool", scope)
            self._constrain_name(node.right, "bool", scope)
            left = self._infer_expr(node.left, scope)
            right = self._infer_expr(node.right, scope)
            for ty, side in ((left, node.left), (right, node.right)):
                if ty is not None and ty != "bool":
                    raise CheckError(
                        f"'{node.op}' expects bool, got {ty}",
                        side.line,
                        side.column,
                        self.filename,
                    )
            return "bool"
        left = self._infer_expr(node.left, scope)
        right = self._infer_expr(node.right, scope)
        if left is None and right is not None:
            self._constrain_name(node.left, right, scope)
            left = right
        elif right is None and left is not None:
            self._constrain_name(node.right, left, scope)
            right = left
        if left is None or right is None:
            return None
        if left != right:
            raise CheckError(
                f"cannot apply '{node.op}' to {left} and {right}",
                node.line,
                node.column,
                self.filename,
            )
        if node.op in ("==", "!="):
            # Equality is defined for every type (deep for containers,
            # identity for functions and modules).
            return "bool"
        if node.op in ("<", "<=", ">", ">="):
            if left not in ("i64", "f64", "str"):
                raise CheckError(
                    f"cannot apply '{node.op}' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return "bool"
        if node.op == "+":
            if left not in ("i64", "f64", "str", "list"):
                raise CheckError(
                    f"cannot apply '+' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return left
        if node.op in ("-", "*", "/"):
            if left not in ("i64", "f64"):
                raise CheckError(
                    f"cannot apply '{node.op}' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return left
        if node.op == "%":
            if left not in ("i64", "f64"):
                raise CheckError(
                    f"cannot apply '%' to {left}",
                    node.line,
                    node.column,
                    self.filename,
                )
            return left
        raise CheckError(
            f"unsupported operator '{node.op}'",
            node.line,
            node.column,
            self.filename,
        )

    def _infer_call(self, node: Call, scope: _Scope) -> str | None:
        callee = node.callee
        if isinstance(callee, Member):
            return self._infer_module_call(node, scope)
        if isinstance(callee, Name):
            name = callee.name
            found = self._lookup(name, scope)
            if found is not None:
                # A value (local, top-level binding, or module alias).
                ty = found[0]
                if ty is not None and ty != "fn":
                    raise CheckError(
                        f"cannot call {ty}",
                        callee.line,
                        callee.column,
                        self.filename,
                    )
                for arg in node.args:
                    self._infer_expr(arg, scope)
                return None
            if self._pending_in_closure(name):
                for arg in node.args:
                    self._infer_expr(arg, scope)
                return None
            if name in self.fns:
                return self._infer_named_call(name, node, scope)
            if name in _BUILTINS:
                return self._infer_builtin_call(name, node, scope)
            raise CheckError(
                f"undefined function '{name}'",
                node.line,
                node.column,
                self.filename,
            )
        # Calling an arbitrary expression (a closure in a variable, a
        # value returned by a call, ...): arity is checked at runtime.
        callee_ty = self._infer_expr(callee, scope)
        if callee_ty is not None and callee_ty != "fn":
            raise CheckError(
                f"cannot call {callee_ty}",
                callee.line,
                callee.column,
                self.filename,
            )
        for arg in node.args:
            self._infer_expr(arg, scope)
        return None

    def _infer_named_call(
        self, name: str, node: Call, scope: _Scope
    ) -> str | None:
        stmt = self.fns[name]
        if len(node.args) != len(stmt.params):
            raise CheckError(
                f"'{name}' takes {len(stmt.params)} argument(s), got {len(node.args)}",
                node.line,
                node.column,
                self.filename,
            )
        for arg, param in zip(node.args, stmt.params):
            ty = self._infer_expr(arg, scope)
            if ty is None:
                continue
            key = (name, param)
            old = self.param_types[key]
            if old is None:
                self.param_types[key] = ty
                self._changed = True
            elif old != ty:
                raise CheckError(
                    f"parameter '{param}' of '{name}' is used as both {old} and {ty}",
                    arg.line,
                    arg.column,
                    self.filename,
                )
        return self.ret_types[name]

    def _infer_module_call(self, node: Call, scope: _Scope) -> str | None:
        member = node.callee
        assert isinstance(member, Member)
        if isinstance(member.object, Name):
            native = self._native_of(member.object.name, scope)
            if native is not None:
                params, param_tys, ret = self._native_member(
                    member.object.name, native, member
                )
                if len(node.args) != len(params):
                    raise CheckError(
                        f"'{member.name}' takes {len(params)} argument(s), "
                        f"got {len(node.args)}",
                        node.line,
                        node.column,
                        self.filename,
                    )
                for arg, param_ty in zip(node.args, param_tys):
                    ty = self._infer_expr(arg, scope)
                    if ty is not None and ty != param_ty:
                        raise CheckError(
                            f"parameter of '{member.name}' is {param_ty}, got {ty}",
                            arg.line,
                            arg.column,
                            self.filename,
                        )
                return ret
            info = self._module_of(member.object.name, scope)
            if info is not None:
                if member.name in info.functions:
                    params, param_tys, ret = info.functions[member.name]
                    if len(node.args) != len(params):
                        raise CheckError(
                            f"'{member.name}' takes {len(params)} argument(s), "
                            f"got {len(node.args)}",
                            node.line,
                            node.column,
                            self.filename,
                        )
                    for arg, param_ty in zip(node.args, param_tys):
                        ty = self._infer_expr(arg, scope)
                        if (
                            ty is not None
                            and param_ty is not None
                            and ty != param_ty
                        ):
                            raise CheckError(
                                f"parameter of '{member.name}' is {param_ty}, "
                                f"got {ty}",
                                arg.line,
                                arg.column,
                                self.filename,
                            )
                    return ret
                if member.name in info.bindings:
                    binding_ty = info.bindings[member.name][0]
                    if binding_ty is not None and binding_ty != "fn":
                        raise CheckError(
                            f"cannot call {binding_ty}",
                            member.line,
                            member.column,
                            self.filename,
                        )
                    for arg in node.args:
                        self._infer_expr(arg, scope)
                    return None
                if member.name in info.modules:
                    raise CheckError(
                        "cannot call module",
                        member.line,
                        member.column,
                        self.filename,
                    )
                raise CheckError(
                    f"module '{member.object.name}' has no binding '{member.name}'",
                    member.line,
                    member.column,
                    self.filename,
                )
        ty = self._infer_expr(member.object, scope)
        if ty is not None and ty != "module":
            raise CheckError(
                f"member access expects a module, got {ty}",
                member.object.line,
                member.object.column,
                self.filename,
            )
        for arg in node.args:
            self._infer_expr(arg, scope)
        return None

    def _infer_builtin_call(
        self, name: str, node: Call, scope: _Scope
    ) -> str | None:
        args = node.args

        def _arity(want: str, ok: bool) -> None:
            if not ok:
                raise CheckError(
                    f"'{name}' takes {want} argument(s), got {len(args)}",
                    node.line,
                    node.column,
                    self.filename,
                )

        def _arg(i: int) -> str | None:
            return self._infer_expr(args[i], scope)

        def _expect(i: int, want: tuple[str, ...], what: str) -> None:
            ty = self._infer_expr(args[i], scope)
            if ty is not None and ty not in want:
                raise CheckError(
                    f"{name}() expects {what}, got {ty}",
                    args[i].line,
                    args[i].column,
                    self.filename,
                )

        def _expect_key(i: int) -> None:
            ty = self._infer_expr(args[i], scope)
            if ty is not None and ty not in ("i64", "bool", "str"):
                raise CheckError(
                    "map key must be int, bool, or str",
                    args[i].line,
                    args[i].column,
                    self.filename,
                )

        def _expect_convertible(i: int, target: str) -> None:
            ty = self._infer_expr(args[i], scope)
            if ty is not None and ty not in ("i64", "f64", "str"):
                raise CheckError(
                    f"cannot convert {ty} to {target}",
                    args[i].line,
                    args[i].column,
                    self.filename,
                )

        if name == "print":
            for arg in args:
                self._infer_expr(arg, scope)
            return "unit"
        if name == "str":
            _arity("1", len(args) == 1)
            _arg(0)
            return "str"
        if name == "int":
            _arity("1", len(args) == 1)
            _expect_convertible(0, "int")
            return "i64"
        if name == "float":
            _arity("1", len(args) == 1)
            _expect_convertible(0, "float")
            return "f64"
        if name == "len":
            _arity("1", len(args) == 1)
            _expect(0, ("str", "list", "map"), "str, list, or map")
            return "i64"
        if name == "push":
            _arity("2", len(args) == 2)
            _expect(0, ("list",), "a list")
            _arg(1)
            return "unit"
        if name == "pop":
            _arity("1", len(args) == 1)
            _expect(0, ("list",), "a list")
            return None
        if name == "keys":
            _arity("1", len(args) == 1)
            _expect(0, ("map",), "a map")
            return "list"
        if name == "has":
            _arity("2", len(args) == 2)
            _expect(0, ("map",), "a map")
            _expect_key(1)
            return "bool"
        if name == "get":
            _arity("2", len(args) == 2)
            _expect(0, ("map",), "a map")
            _expect_key(1)
            return "result"
        if name == "range":
            _arity("1 or 2", len(args) in (1, 2))
            for i, arg in enumerate(args):
                ty = self._infer_expr(arg, scope)
                if ty is not None and ty != "i64":
                    raise CheckError(
                        f"range() arguments must be int, got {ty}",
                        arg.line,
                        arg.column,
                        self.filename,
                    )
            return "list"
        if name == "typeof":
            _arity("1", len(args) == 1)
            _arg(0)
            return "str"
        if name in ("is_ok", "is_err"):
            _arity("1", len(args) == 1)
            _expect(0, ("result",), "a result")
            return "bool"
        if name == "unwrap":
            _arity("1", len(args) == 1)
            _expect(0, ("result",), "a result")
            return None
        if name == "unwrap_err":
            _arity("1", len(args) == 1)
            _expect(0, ("result",), "a result")
            return "str"
        if name == "assert":
            _arity("1 or 2", len(args) in (1, 2))
            ty = self._infer_expr(args[0], scope)
            if ty is not None and ty != "bool":
                raise CheckError(
                    f"assert condition must be bool, got {ty}",
                    args[0].line,
                    args[0].column,
                    self.filename,
                )
            if len(args) == 2:
                ty = self._infer_expr(args[1], scope)
                if ty is not None and ty != "str":
                    raise CheckError(
                        f"assert message must be str, got {ty}",
                        args[1].line,
                        args[1].column,
                        self.filename,
                    )
            return "unit"
        raise CheckError(
            f"builtin '{name}' is not supported by the C backend yet",
            node.line,
            node.column,
            self.filename,
        )

    def _infer_fn_expr(self, node: FnExpr, scope: _Scope) -> str:
        """Infer a closure: params from uses, return from returns.

        The body is checked in the ENCLOSING scope (closures capture
        it), with the parameters pushed on top. The key is synthetic
        but stable: "<fn at L:C>".
        """
        key = f"<fn at {node.line}:{node.column}>"
        if key not in self.ret_types:
            self.ret_types[key] = None
            self._fn_params[key] = list(node.params)
            for param in node.params:
                self.param_types[(key, param)] = None
        saved_fn = self._current_fn
        saved_top = self._top_defined
        self._current_fn = key
        self._top_defined = set(self.top_types)
        scope.push()
        try:
            for param in node.params:
                scope.define(
                    param,
                    self.param_types[(key, param)],
                    False,
                    node,
                    self.filename,
                )
            self._infer_block(node.body, scope, key)
        finally:
            scope.pop()
            self._current_fn = saved_fn
            self._top_defined = saved_top
        return "fn"



def check_source(
    source: str,
    filename: str = "<input>",
    base_dir: str | Path | None = None,
) -> CheckResult:
    """Check Skynet source. Never raises for bad input: parse errors and
    inference errors are returned as issues. Relative imports resolve
    against `base_dir` (default: the filename's directory, else cwd)."""
    if filename is None:
        filename = "<input>"
    try:
        program = parse_source(source, filename)
    except SkynetError as err:
        return CheckResult([CheckIssue.from_error(err, filename)])
    try:
        checker = TypeChecker(program, filename, collect=True, base_dir=base_dir)
    except CheckError as err:
        # A broken top-level table (duplicate definitions, bad import)
        # is fatal to the check itself; report it as the single issue.
        return CheckResult([CheckIssue.from_error(err, filename)])
    return CheckResult(checker.check())


def check_file(path: str | Path) -> CheckResult:
    """Check a file on disk. Raises OSError when it cannot be read."""
    path = Path(path)
    return check_source(
        path.read_text(encoding="utf-8"), str(path), base_dir=path.parent
    )


def main(argv: list[str] | None = None) -> int:
    """`python -m skynet check <file.sky>...`.

    Prints one shared-shape diagnostic line (`file:line:col: CODE:
    message`, see parity/DIAGNOSTICS.md) per issue (to stderr) and
    exits 1 when any file has issues, 0 when all are clean. Silent
    on success.
    """
    if argv is None:
        args = sys.argv[1:]
    else:
        args = list(argv)
    files = [a for a in args if not a.startswith("-")]
    if not files or len(files) != len(args):
        sys.stderr.write("usage: python -m skynet check <file.sky>...\n")
        return 2
    found = 0
    for f in files:
        path = Path(f)
        if not path.is_file():
            sys.stderr.write(f"{f}: SKY1001: file not found\n")
            return 2
        try:
            result = check_file(path)
        except OSError as err:
            sys.stderr.write(f"{f}: SKY1001: cannot read file: {err}\n")
            return 2
        for issue in result.issues:
            sys.stderr.write(issue.format() + "\n")
        found += len(result.issues)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
