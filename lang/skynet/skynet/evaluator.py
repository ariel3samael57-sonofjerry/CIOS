"""Tree-walking evaluator for Skynet v0.1."""

from __future__ import annotations

import io
import math
import sys
from pathlib import Path

from skynet.ast import (
    Assign,
    Binary,
    Block,
    BoolLit,
    Break,
    Call,
    Continue,
    ErrLit,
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
    Return,
    StrLit,
    TryOp,
    Unary,
    UnitLit,
    While,
)
from skynet.builtins import make_builtin_env
from skynet.env import Env
from skynet.errors import (
    BreakSignal,
    ContinueSignal,
    ReturnSignal,
    SkynetError,
)
from skynet.lexer import Lexer, is_identifier
from skynet.parser import Parser
from skynet.values import (
    UNIT,
    Builtin,
    Function,
    Module,
    Result,
    SkyList,
    SkyMap,
    debug,
    type_name,
    values_equal,
)

_CMP = {
    "==": None,
    "!=": None,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
}


class World:
    """Shared builtins, stdout, and the module cache for one process run."""

    def __init__(self, stdout) -> None:
        self.stdout = stdout
        self.builtin_env = make_builtin_env(stdout)
        self.modules: dict[str, Module] = {}
        self.loading: set[str] = set()

    def load_stdlib_fs(self) -> Module:
        key = "<stdlib:fs>"
        cached = self.modules.get(key)
        if cached is not None:
            return cached
        from skynet.stdlib_fs import make_fs_module

        module = make_fs_module()
        self.modules[key] = module
        return module

    def load_stdlib_ai(self) -> Module:
        key = "<stdlib:ai>"
        cached = self.modules.get(key)
        if cached is not None:
            return cached
        from skynet.stdlib_ai import make_ai_module

        module = make_ai_module()
        self.modules[key] = module
        return module

    def load_stdlib_hash(self) -> Module:
        key = "<stdlib:hash>"
        cached = self.modules.get(key)
        if cached is not None:
            return cached
        from skynet.stdlib_hash import make_hash_module

        module = make_hash_module()
        self.modules[key] = module
        return module

    def load_stdlib_linalg(self) -> Module:
        key = "<stdlib:linalg>"
        cached = self.modules.get(key)
        if cached is not None:
            return cached
        from skynet.stdlib_linalg import make_linalg_module

        module = make_linalg_module()
        self.modules[key] = module
        return module

    def load_stdlib_fixed(self) -> Module:
        key = "<stdlib:fixed>"
        cached = self.modules.get(key)
        if cached is not None:
            return cached
        from skynet.stdlib_fixed import make_fixed_module

        module = make_fixed_module()
        self.modules[key] = module
        return module

    def load_stdlib_proc(self) -> Module:
        key = "<stdlib:proc>"
        cached = self.modules.get(key)
        if cached is not None:
            return cached
        from skynet.stdlib_proc import make_proc_module

        module = make_proc_module()
        self.modules[key] = module
        return module

    def load(self, path: Path) -> Module:
        key = str(path)
        cached = self.modules.get(key)
        if cached is not None:
            return cached
        if key in self.loading:
            raise SkynetError(f"circular import of '{path.name}'")
        self.loading.add(key)
        try:
            try:
                source = path.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError:
                raise SkynetError(f"import is not valid UTF-8: {path.name}") from None
            except OSError as err:
                raise SkynetError(f"cannot read import '{path.name}': {err.strerror}") from None
            filename = _display_path(path)
            interpreter = Interpreter(self, filename, path)
            interpreter.run(source)
            module = Module(path.stem, interpreter.env)
            self.modules[key] = module
            return module
        finally:
            self.loading.discard(key)


class Interpreter:
    def __init__(self, world: World, filename: str, source_path: Path | None) -> None:
        self.world = world
        self.filename = filename
        self.source_path = source_path
        self.env = Env(world.builtin_env)
        self.fn_depth = 0

    def run(self, source: str) -> object:
        try:
            return self._run(source)
        except RecursionError:
            raise SkynetError("recursion limit exceeded", filename=self.filename) from None
        except ReturnSignal:
            raise SkynetError("return outside of a function", filename=self.filename) from None
        except BreakSignal:
            raise SkynetError("break outside of a loop", filename=self.filename) from None
        except ContinueSignal:
            raise SkynetError("continue outside of a loop", filename=self.filename) from None

    def _run(self, source: str) -> object:
        tokens = Lexer(source, self.filename).tokenize()
        program = Parser(tokens, self.filename).parse()
        result: object = UNIT
        for statement in program.statements:
            result = self.exec(statement)
        return result

    def exec(self, stmt: Node) -> object:
        if isinstance(stmt, ExprStmt):
            return self.eval(stmt.expr)
        if isinstance(stmt, Let):
            value = self.eval(stmt.expr)
            self.env.define(
                stmt.name, value, stmt.mutable, stmt.line, stmt.column, self.filename
            )
        elif isinstance(stmt, FnStmt):
            function = Function(stmt.params, stmt.body, self.env, stmt.name, self.filename)
            self.env.define(
                stmt.name, function, False, stmt.line, stmt.column, self.filename
            )
        elif isinstance(stmt, Return):
            value = UNIT if stmt.expr is None else self.eval(stmt.expr)
            raise ReturnSignal(value)
        elif isinstance(stmt, If):
            self._exec_if(stmt)
        elif isinstance(stmt, While):
            self._exec_while(stmt)
        elif isinstance(stmt, For):
            self._exec_for(stmt)
        elif isinstance(stmt, Break):
            raise BreakSignal()
        elif isinstance(stmt, Continue):
            raise ContinueSignal()
        elif isinstance(stmt, Block):
            self.exec_block(stmt)
        elif isinstance(stmt, Assign):
            self._assign(stmt)
        elif isinstance(stmt, Import):
            self._import(stmt)
        else:
            raise SkynetError(f"internal: unknown statement {type(stmt).__name__}")
        return UNIT

    def exec_block(self, block: Block) -> None:
        previous = self.env
        self.env = Env(previous)
        try:
            for statement in block.statements:
                self.exec(statement)
        finally:
            self.env = previous

    def eval(self, node: Node) -> object:
        if isinstance(node, IntLit):
            return node.value
        if isinstance(node, FloatLit):
            return node.value
        if isinstance(node, StrLit):
            return node.value
        if isinstance(node, BoolLit):
            return node.value
        if isinstance(node, UnitLit):
            return UNIT
        if isinstance(node, Name):
            return self.env.get(node.name, node.line, node.column, self.filename)
        if isinstance(node, ListLit):
            return SkyList([self.eval(element) for element in node.elements])
        if isinstance(node, MapLit):
            mapping = SkyMap()
            for key_node, value_node in node.entries:
                key = self.eval(key_node)
                self._require_map_key(key, key_node)
                value = self.eval(value_node)
                mapping.set(key, value)
            return mapping
        if isinstance(node, OkLit):
            return Result(True, self.eval(node.expr))
        if isinstance(node, ErrLit):
            value = self.eval(node.expr)
            if type(value) is not str:
                self.fail(node, f"Err() expects a str, got {type_name(value)}")
            return Result(False, value)
        if isinstance(node, FnExpr):
            return Function(node.params, node.body, self.env, None, self.filename)
        if isinstance(node, Unary):
            return self._unary(node)
        if isinstance(node, Binary):
            return self._binary(node)
        if isinstance(node, Call):
            return self._call(node)
        if isinstance(node, Index):
            container = self.eval(node.object)
            index = self.eval(node.index)
            return self._read_index(container, index, node)
        if isinstance(node, Member):
            obj = self.eval(node.object)
            if type(obj) is not Module:
                self.fail(node, f"member access expects a module, got {type_name(obj)}")
            return obj.get(node.name, node.line, node.column, self.filename)
        if isinstance(node, TryOp):
            return self._try(node)
        self.fail(node, f"internal: unknown expression {type(node).__name__}")
        return UNIT

    def _exec_if(self, stmt: If) -> None:
        cond = self.eval(stmt.cond)
        self._expect_bool(cond, stmt.cond, "condition")
        if cond:
            self.exec_block(stmt.then_branch)
        elif isinstance(stmt.else_branch, If):
            self._exec_if(stmt.else_branch)
        elif isinstance(stmt.else_branch, Block):
            self.exec_block(stmt.else_branch)

    def _exec_while(self, stmt: While) -> None:
        while True:
            cond = self.eval(stmt.cond)
            self._expect_bool(cond, stmt.cond, "condition")
            if not cond:
                return
            try:
                self.exec_block(stmt.body)
            except ContinueSignal:
                continue
            except BreakSignal:
                return

    def _exec_for(self, stmt: For) -> None:
        iterable = self.eval(stmt.iterable)
        items = self._iterate(iterable, stmt.iterable)
        for item in items:
            previous = self.env
            self.env = Env(previous)
            try:
                self.env.define(stmt.name, item, False, stmt.line, stmt.column, self.filename)
                try:
                    self.exec_block(stmt.body)
                except ContinueSignal:
                    pass
            except BreakSignal:
                break
            finally:
                self.env = previous

    def _iterate(self, iterable: object, node: Node) -> list:
        if type(iterable) is SkyList:
            return list(iterable.items)
        if type(iterable) is str:
            return list(iterable)
        if type(iterable) is SkyMap:
            return list(iterable.keys())
        self.fail(node, f"for-in expects a list, string, or map, got {type_name(iterable)}")
        return []

    def _assign(self, stmt: Assign) -> None:
        if isinstance(stmt.target, Name):
            value = self.eval(stmt.expr)
            self.env.set(stmt.target.name, value, stmt.target.line, stmt.target.column, self.filename)
            return
        if isinstance(stmt.target, Index):
            container = self._eval_place(stmt.target.object)
            index = self.eval(stmt.target.index)
            value = self.eval(stmt.expr)
            self._write_index(container, index, value, stmt.target)
            return
        self.fail(stmt, "invalid assignment target")

    def _eval_place(self, node: Node) -> object:
        if isinstance(node, (Name, Member)):
            return self.eval(node)
        if isinstance(node, Index):
            container = self._eval_place(node.object)
            index = self.eval(node.index)
            return self._read_index(container, index, node)
        self.fail(node, "invalid assignment target")
        return UNIT

    def _import(self, stmt: Import) -> None:
        alias = stmt.alias if stmt.alias is not None else Path(stmt.path).stem
        if not is_identifier(alias):
            self.fail(
                stmt,
                f"import name '{alias}' is not an identifier; use import ... as name",
            )
        if stmt.path == "fs":
            try:
                module = self.world.load_stdlib_fs()
            except SkynetError as err:
                err.attach(stmt.line, stmt.column, self.filename)
                raise
            self.env.define(alias, module, False, stmt.line, stmt.column, self.filename)
            return
        if stmt.path == "ai":
            try:
                module = self.world.load_stdlib_ai()
            except SkynetError as err:
                err.attach(stmt.line, stmt.column, self.filename)
                raise
            self.env.define(alias, module, False, stmt.line, stmt.column, self.filename)
            return
        if stmt.path == "hash":
            try:
                module = self.world.load_stdlib_hash()
            except SkynetError as err:
                err.attach(stmt.line, stmt.column, self.filename)
                raise
            self.env.define(alias, module, False, stmt.line, stmt.column, self.filename)
            return
        if stmt.path == "linalg":
            try:
                module = self.world.load_stdlib_linalg()
            except SkynetError as err:
                err.attach(stmt.line, stmt.column, self.filename)
                raise
            self.env.define(alias, module, False, stmt.line, stmt.column, self.filename)
            return
        if stmt.path == "fixed":
            try:
                module = self.world.load_stdlib_fixed()
            except SkynetError as err:
                err.attach(stmt.line, stmt.column, self.filename)
                raise
            self.env.define(alias, module, False, stmt.line, stmt.column, self.filename)
            return

        if stmt.path == "proc":
            try:
                module = self.world.load_stdlib_proc()
            except SkynetError as err:
                err.attach(stmt.line, stmt.column, self.filename)
                raise
            self.env.define(alias, module, False, stmt.line, stmt.column, self.filename)
            return
        base = Path.cwd() if self.source_path is None else self.source_path.parent
        raw = Path(stmt.path)
        path = raw if raw.is_absolute() else base / raw
        try:
            path = path.resolve()
        except OSError:
            self.fail(stmt, f"cannot import '{stmt.path}': file not found")
        if not path.is_file():
            self.fail(stmt, f"cannot import '{stmt.path}': file not found")
        try:
            module = self.world.load(path)
        except SkynetError as err:
            err.attach(stmt.line, stmt.column, self.filename)
            raise
        self.env.define(alias, module, False, stmt.line, stmt.column, self.filename)

    def _call(self, node: Call) -> object:
        callee = self.eval(node.callee)
        args = [self.eval(arg) for arg in node.args]
        if type(callee) is Builtin:
            try:
                return callee.fn(args)
            except SkynetError as err:
                err.attach(node.line, node.column, self.filename)
                raise
        if type(callee) is not Function:
            self.fail(node, f"cannot call {type_name(callee)}")
        if len(args) != len(callee.params):
            self.fail(node, _arity_message(callee, len(args)))
        previous_env = self.env
        previous_depth = self.fn_depth
        previous_file = self.filename
        self.env = Env(callee.env)
        self.fn_depth = previous_depth + 1
        self.filename = callee.filename
        try:
            for name, value in zip(callee.params, args):
                self.env.define(name, value, False, node.line, node.column, self.filename)
            try:
                self.exec_block(callee.body)
            except ReturnSignal as signal:
                return signal.value
            except (BreakSignal, ContinueSignal):
                self.fail(node, "break or continue escaped a function")
            return UNIT
        except SkynetError as err:
            err.attach(node.line, node.column, callee.filename)
            raise
        finally:
            self.env = previous_env
            self.fn_depth = previous_depth
            self.filename = previous_file

    def _try(self, node: TryOp) -> object:
        if self.fn_depth <= 0:
            self.fail(node, "'?' outside of a function")
        value = self.eval(node.expr)
        if type(value) is not Result:
            self.fail(node, f"'?' expects a result, got {type_name(value)}")
        if not value.ok:
            raise ReturnSignal(value)
        return value.value

    def _unary(self, node: Unary) -> object:
        value = self.eval(node.expr)
        if node.op == "-":
            if type(value) is int:
                return -value
            if type(value) is float:
                return self._finite(-value, node)
            self.fail(node, f"unary '-' expects int or float, got {type_name(value)}")
        if node.op == "not":
            self._expect_bool(value, node.expr, "not")
            return not value
        self.fail(node, f"internal: unknown unary {node.op}")
        return UNIT

    def _binary(self, node: Binary) -> object:
        if node.op == "and":
            left = self.eval(node.left)
            self._expect_bool(left, node.left, "and")
            if not left:
                return False
            right = self.eval(node.right)
            self._expect_bool(right, node.right, "and")
            return right
        if node.op == "or":
            left = self.eval(node.left)
            self._expect_bool(left, node.left, "or")
            if left:
                return True
            right = self.eval(node.right)
            self._expect_bool(right, node.right, "or")
            return right
        left = self.eval(node.left)
        right = self.eval(node.right)
        if node.op == "+":
            return self._add(left, right, node)
        if node.op == "-":
            return self._num(left, right, node, lambda a, b: a - b)
        if node.op == "*":
            return self._num(left, right, node, lambda a, b: a * b)
        if node.op == "/":
            return self._div(left, right, node)
        if node.op == "%":
            return self._mod(left, right, node)
        if node.op in _CMP:
            return self._compare(node.op, left, right, node)
        self.fail(node, f"internal: unknown operator {node.op}")
        return UNIT

    def _add(self, left: object, right: object, node: Node) -> object:
        if type(left) is int and type(right) is int:
            return left + right
        if type(left) is float and type(right) is float:
            return self._finite(left + right, node)
        if type(left) is str and type(right) is str:
            return left + right
        if type(left) is SkyList and type(right) is SkyList:
            return SkyList(left.items + right.items)
        self.fail(node, f"cannot apply '+' to {type_name(left)} and {type_name(right)}")
        return UNIT

    def _num(self, left: object, right: object, node: Node, op) -> object:
        if type(left) is int and type(right) is int:
            return op(left, right)
        if type(left) is float and type(right) is float:
            return self._finite(op(left, right), node)
        self.fail(
            node,
            f"cannot apply '{node.op}' to {type_name(left)} and {type_name(right)}",
        )
        return UNIT

    def _div(self, left: object, right: object, node: Node) -> object:
        if type(left) is int and type(right) is int:
            if right == 0:
                self.fail(node, "division by zero")
            return _div_trunc(left, right)
        if type(left) is float and type(right) is float:
            if right == 0.0:
                self.fail(node, "division by zero")
            return self._finite(left / right, node)
        self.fail(node, f"cannot apply '/' to {type_name(left)} and {type_name(right)}")
        return UNIT

    def _mod(self, left: object, right: object, node: Node) -> object:
        if type(left) is int and type(right) is int:
            if right == 0:
                self.fail(node, "modulo by zero")
            quotient = _div_trunc(left, right)
            return left - right * quotient
        if type(left) is float and type(right) is float:
            if right == 0.0:
                self.fail(node, "modulo by zero")
            quotient = self._finite(left / right, node)
            truncated = math.trunc(quotient)
            return self._finite(left - right * truncated, node)
        self.fail(node, f"cannot apply '%' to {type_name(left)} and {type_name(right)}")
        return UNIT

    def _compare(self, op: str, left: object, right: object, node: Node) -> bool:
        if op in ("==", "!="):
            equal = values_equal(left, right, node.line, node.column, self.filename)
            return equal if op == "==" else not equal
        left_type = type_name(left)
        right_type = type_name(right)
        if left_type != right_type or left_type not in ("int", "float", "str"):
            self.fail(node, f"cannot compare {left_type} and {right_type}")
        return bool(_CMP[op](left, right))

    def _read_index(self, container: object, index: object, node: Node) -> object:
        if type(container) is SkyList:
            if type(index) is not int:
                self.fail(node, "list index must be int")
            if index < 0 or index >= len(container.items):
                self.fail(node, "list index out of range")
            return container.items[index]
        if type(container) is str:
            if type(index) is not int:
                self.fail(node, "string index must be int")
            if index < 0 or index >= len(container):
                self.fail(node, "string index out of range")
            return container[index]
        if type(container) is SkyMap:
            self._require_map_key(index, node)
            if not container.has(index):
                self.fail(node, "missing key " + debug(index))
            return container.get(index)
        self.fail(node, f"cannot index {type_name(container)}")
        return UNIT

    def _write_index(self, container: object, index: object, value: object, node: Node) -> None:
        if type(container) is str:
            self.fail(node, "strings are immutable")
        if type(container) is SkyList:
            if type(index) is not int:
                self.fail(node, "list index must be int")
            if index < 0 or index >= len(container.items):
                self.fail(node, "list index out of range")
            container.items[index] = value
            return
        if type(container) is SkyMap:
            self._require_map_key(index, node)
            container.set(index, value)
            return
        self.fail(node, f"cannot index {type_name(container)}")

    def _require_map_key(self, key: object, node: Node) -> None:
        if type(key) not in (int, bool, str):
            self.fail(node, "map key must be int, bool, or str")

    def _expect_bool(self, value: object, node: Node, what: str) -> None:
        if type(value) is not bool:
            self.fail(node, f"{what} expects bool, got {type_name(value)}")

    def _finite(self, value: float, node: Node) -> float:
        if not math.isfinite(value):
            self.fail(node, "float result is not finite")
        return value

    def fail(self, node: Node, message: str) -> None:
        raise SkynetError(message, node.line, node.column, self.filename)


def _div_trunc(left: int, right: int) -> int:
    """Integer division toward zero, matching a future C backend."""
    quotient = abs(left) // abs(right)
    if (left < 0) != (right < 0):
        return -quotient
    return quotient


def _arity_message(function: Function, got: int) -> str:
    expected = len(function.params)
    word = "argument" if expected == 1 else "arguments"
    name = function.name or "function"
    return f"{name} expected {expected} {word}, got {got}"


def _display_path(path: Path) -> str:
    resolved = path.resolve()
    try:
        return resolved.relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return resolved.as_posix()


def run_source(
    source: str,
    *,
    filename: str = "<stdin>",
    stdout=None,
    source_path: Path | str | None = None,
) -> tuple[object, str]:
    """Execute `source`. Returns the last statement's value and captured output.

    When `stdout` is omitted, output is captured and returned. Pass a stream to
    write through it; the returned text is that stream's `getvalue()` when it
    has one, otherwise an empty string.
    """
    if stdout is None:
        stdout = io.StringIO()
    if source_path is not None and not isinstance(source_path, Path):
        source_path = Path(source_path)
    world = World(stdout)
    interpreter = Interpreter(world, filename, source_path)
    value = interpreter.run(source)
    output = stdout.getvalue() if hasattr(stdout, "getvalue") else ""
    return value, output


def run_file(path: Path, stdout=None) -> None:
    if stdout is None:
        stdout = sys.stdout
    try:
        source = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise SkynetError(f"{path} is not valid UTF-8") from None
    world = World(stdout)
    interpreter = Interpreter(world, _user_filename(path), path.resolve())
    interpreter.run(source)


def _user_filename(path: Path) -> str:
    try:
        return path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return path.as_posix()
