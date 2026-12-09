"""Borg tree-walking interpreter (job #422).

Executes the AST defined in borg.ast_nodes: variables, functions,
control flow, and device calls via the IoT runtime.

The interpreter walks the tree directly (no bytecode). It is kept
small and deterministic for constrained devices: a step limit bounds
loops, and all device access goes through an injected runtime object
(duck-typed: ``has_device(name)`` / ``call_device(name, *args)``), so
tests run offline with a fake runtime. Paper/testnet only; no secrets.
"""

try:
    from .ast_nodes import (  # type: ignore
        Assign, Attribute, BinaryOp, Call, ClassDef, DeviceDecl, For,
        FunctionDef, Identifier, If, Index, Literal, Pass, Return,
        StreamDecl, UnaryOp, While,
    )
except ImportError:  # pragma: no cover - direct file import
    from ast_nodes import (
        Assign, Attribute, BinaryOp, Call, ClassDef, DeviceDecl, For,
        FunctionDef, Identifier, If, Index, Literal, Pass, Return,
        StreamDecl, UnaryOp, While,
    )

__all__ = ["Interpreter", "Environment", "BorgFunction", "BorgRuntimeError", "interpret"]


class BorgRuntimeError(Exception):
    """A runtime error in a Borg program (undefined name, bad type, ...)."""


class _Return(Exception):
    """Internal control-flow exception carrying a function's return value."""

    def __init__(self, value=None):
        super().__init__()
        self.value = value


class Environment:
    """Lexically scoped variable store (a chain of dicts)."""

    def __init__(self, parent=None):
        self.values = {}
        self.parent = parent

    def define(self, name, value):
        self.values[name] = value

    def get(self, name):
        if name in self.values:
            return self.values[name]
        if self.parent is not None:
            return self.parent.get(name)
        raise BorgRuntimeError("undefined variable: %r" % name)

    def assign(self, name, value):
        if name in self.values:
            self.values[name] = value
            return
        if self.parent is not None:
            self.parent.assign(name, value)
            return
        raise BorgRuntimeError("assignment to undefined variable: %r" % name)


class BorgFunction:
    """A user-defined Borg function (closure over its defining env)."""

    def __init__(self, decl, closure, interpreter):
        self.decl = decl
        self.closure = closure
        self.interpreter = interpreter

    def __call__(self, *args):
        if len(args) != len(self.decl.params):
            raise BorgRuntimeError(
                "function %r takes %d argument(s), got %d"
                % (self.decl.name, len(self.decl.params), len(args)))
        env = Environment(self.closure)
        for name, value in zip(self.decl.params, args):
            env.define(name, value)
        try:
            self.interpreter.execute_block(self.decl.body, env)
        except _Return as ret:
            return ret.value
        return None

    def __repr__(self):
        return "<borg fn %s>" % self.decl.name


_BUILTINS = {
    "print": None, "len": len, "str": str, "int": int,
    "float": float, "bool": bool, "range": range, "abs": abs,
}


class Interpreter:
    """Walks a Borg AST (list of statements) and executes it.

    Visitor methods take only the node (see Node.accept); the active
    environment lives in ``self._env`` and is saved/restored around
    every nested execute/evaluate so function calls get fresh scopes.
    """

    def __init__(self, runtime=None, max_steps=10000):
        self.globals = Environment()
        self._env = self.globals
        self.runtime = runtime  # injected IoT runtime (or None)
        self.max_steps = max_steps
        self.steps = 0
        self.output = []  # values passed to builtin print(), for tests
        for name, fn in _BUILTINS.items():
            self.globals.define(name, self._print if name == "print" else fn)

    def _print(self, *args):
        self.output.append(" ".join(str(a) for a in args))
        print(*args)

    def _tick(self):
        self.steps += 1
        if self.steps > self.max_steps:
            raise BorgRuntimeError("step limit exceeded (%d)" % self.max_steps)

    # -- entry points -------------------------------------------------
    def interpret(self, program):
        """Execute a list of statements; return the last statement value."""
        result = None
        for stmt in program:
            result = self.execute(stmt, self.globals)
        return result

    def run(self, program):
        if isinstance(program, (list, tuple)):
            return self.interpret(list(program))
        return self.interpret([program])

    def execute_block(self, stmts, env):
        for stmt in stmts:
            self.execute(stmt, env)

    def execute(self, stmt, env):
        self._tick()
        prev, self._env = self._env, env
        try:
            return stmt.accept(self)
        finally:
            self._env = prev

    def evaluate(self, expr):
        self._tick()
        return expr.accept(self)

    def generic_visit(self, node):
        raise BorgRuntimeError("cannot execute node: %s" % type(node).__name__)

    # -- expressions --------------------------------------------------
    def visit_Literal(self, node):
        return node.value

    def visit_Identifier(self, node):
        return self._env.get(node.name)

    def visit_BinaryOp(self, node):
        if node.op == "and":
            return self.evaluate(node.left) and self.evaluate(node.right)
        if node.op == "or":
            return self.evaluate(node.left) or self.evaluate(node.right)
        left = self.evaluate(node.left)
        right = self.evaluate(node.right)
        ops = {"+": lambda a, b: a + b, "-": lambda a, b: a - b,
               "*": lambda a, b: a * b, "/": lambda a, b: a / b,
               "%": lambda a, b: a % b, "==": lambda a, b: a == b,
               "!=": lambda a, b: a != b, "<": lambda a, b: a < b,
               "<=": lambda a, b: a <= b, ">": lambda a, b: a > b,
               ">=": lambda a, b: a >= b}
        try:
            return ops[node.op](left, right)
        except KeyError:
            raise BorgRuntimeError("unknown operator: %r" % node.op)
        except (TypeError, ZeroDivisionError) as exc:
            raise BorgRuntimeError("bad operands for %r: %s" % (node.op, exc))

    def visit_UnaryOp(self, node):
        value = self.evaluate(node.operand)
        if node.op == "-":
            return -value
        if node.op == "not":
            return not value
        raise BorgRuntimeError("unknown unary operator: %r" % node.op)

    def visit_Call(self, node):
        args = [self.evaluate(arg) for arg in node.args]
        if isinstance(node.func, Identifier):
            name = node.func.name
            try:
                callee = self._env.get(name)
            except BorgRuntimeError:
                callee = None
            # Only a callable env value is a function; a DeviceDecl leaves
            # a non-callable {"device": ...} placeholder, which must fall
            # through to the runtime device call below.
            if callable(callee):
                return callee(*args)
            if self.runtime is not None and self.runtime.has_device(name):
                return self.runtime.call_device(name, *args)
            raise BorgRuntimeError("undefined function or device: %r" % name)
        callee = self.evaluate(node.func)
        if not callable(callee):
            raise BorgRuntimeError("value is not callable: %r" % (callee,))
        return callee(*args)

    def visit_Index(self, node):
        return self.evaluate(node.value)[self.evaluate(node.index)]

    def visit_Attribute(self, node):
        target = self.evaluate(node.value)
        if isinstance(target, dict):
            return target[node.attr]
        return getattr(target, node.attr)

    # -- statements ---------------------------------------------------
    def visit_Assign(self, node):
        value = self.evaluate(node.value)
        if isinstance(node.target, Identifier):
            try:
                self._env.assign(node.target.name, value)
            except BorgRuntimeError:
                self._env.define(node.target.name, value)
        elif isinstance(node.target, Index):
            base = self.evaluate(node.target.value)
            base[self.evaluate(node.target.index)] = value
        else:
            raise BorgRuntimeError("invalid assignment target")
        return value

    def visit_If(self, node):
        if self.evaluate(node.condition):
            self.execute_block(node.body, self._env)
        else:
            self.execute_block(node.orelse, self._env)

    def visit_While(self, node):
        while self.evaluate(node.condition):
            self.execute_block(node.body, self._env)

    def visit_For(self, node):
        for value in self.evaluate(node.iterable):
            if isinstance(node.target, Identifier):
                self._env.define(node.target.name, value)
            self.execute_block(node.body, self._env)

    def visit_Return(self, node):
        raise _Return(self.evaluate(node.value) if node.value else None)

    def visit_Pass(self, node):
        return None

    def visit_FunctionDef(self, node):
        self._env.define(node.name, BorgFunction(node, self._env, self))

    def visit_ClassDef(self, node):
        raise BorgRuntimeError("classes are not supported yet: %r" % node.name)

    # -- device / stream constructs -----------------------------------
    def visit_DeviceDecl(self, node):
        # device <name>: <type> -- register with the IoT runtime if any.
        if self.runtime is not None and hasattr(self.runtime, "declare_device"):
            self.runtime.declare_device(node.name, node.type)
        self._env.define(node.name, {"device": node.name, "type": node.type})

    def visit_StreamDecl(self, node):
        if self.runtime is not None and hasattr(self.runtime, "declare_stream"):
            source = self.evaluate(node.source)
            sink = self.evaluate(node.sink) if node.sink else None
            self.runtime.declare_stream(node.name, source, sink)
        self._env.define(node.name, {"stream": node.name})


def interpret(program, runtime=None, max_steps=10000):
    """Execute a Borg program (list of AST statements); return last value."""
    return Interpreter(runtime=runtime, max_steps=max_steps).interpret(program)
