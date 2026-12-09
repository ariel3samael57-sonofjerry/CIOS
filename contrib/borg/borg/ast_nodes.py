"""
Borg AST node types.

Defines the core Abstract Syntax Tree (AST) node classes for the Borg language.
These nodes represent expressions, statements, declarations, and device/stream constructs.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Union, Any


@dataclass
class Node:
    """Base class for all AST nodes."""
    # Keyword-only so subclasses can add required positional fields
    # (a defaulted base field would otherwise forbid them).
    line: int = field(default=0, kw_only=True)
    col: int = field(default=0, kw_only=True)

    def accept(self, visitor):
        """Visitor pattern implementation."""
        method_name = f"visit_{type(self).__name__}"
        visitor_method = getattr(visitor, method_name, None)
        if visitor_method:
            return visitor_method(self)
        return getattr(visitor, "generic_visit", lambda node: None)(self)


@dataclass
class Expr(Node):
    """Base class for expression nodes."""
    pass


@dataclass
class Stmt(Node):
    """Base class for statement nodes."""
    pass


# --- Expressions ---

@dataclass
class Literal(Expr):
    """Literal value (int, float, string, bool, None)."""
    value: Any

    @property
    def type(self):
        v = self.value
        if isinstance(v, bool): return 'Bool'
        if isinstance(v, str): return 'String'
        if isinstance(v, (int, float)): return 'Number'
        if v is None: return 'None'
        return self.__class__.__name__


@dataclass
class Identifier(Expr):
    """Variable or function name."""
    name: str

    @property
    def type(self):
        return 'Identifier'

    @property
    def value(self):
        return self.name


@dataclass
class BinaryOp(Expr):
    """Binary operation (e.g., +, -, *, /, ==, !=)."""
    op: str
    left: Expr
    right: Expr

    @property
    def type(self):
        return 'BinaryOp'


@dataclass
class UnaryOp(Expr):
    """Unary operation (e.g., -, not)."""
    op: str
    operand: Expr

    @property
    def type(self):
        return 'UnaryOp'


@dataclass
class Call(Expr):
    """Function call."""
    func: Expr
    args: List[Expr] = field(default_factory=list)

    @property
    def type(self):
        return 'Call'


@dataclass
class Index(Expr):
    """Indexing operation (e.g., arr[i])."""
    value: Expr
    index: Expr


@dataclass
class Attribute(Expr):
    """Attribute access (e.g., obj.attr)."""
    value: Expr
    attr: str


# --- Statements ---

@dataclass
class Assign(Stmt):
    """Assignment statement."""
    target: Expr
    value: Expr

    @property
    def type(self):
        return 'Assign'


@dataclass
class If(Stmt):
    """If statement."""
    condition: Expr
    body: List[Stmt] = field(default_factory=list)
    orelse: List[Stmt] = field(default_factory=list)


@dataclass
class While(Stmt):
    """While loop."""
    condition: Expr
    body: List[Stmt] = field(default_factory=list)


@dataclass
class For(Stmt):
    """For loop."""
    target: Expr
    iterable: Expr
    body: List[Stmt] = field(default_factory=list)


@dataclass
class Return(Stmt):
    """Return statement."""
    value: Optional[Expr] = None


@dataclass
class Pass(Stmt):
    """Pass statement (no-op)."""
    pass


# --- Declarations ---

@dataclass
class FunctionDef(Stmt):
    """Function definition."""
    name: str
    params: List[str] = field(default_factory=list)
    body: List[Stmt] = field(default_factory=list)


@dataclass
class ClassDef(Stmt):
    """Class definition."""
    name: str
    bases: List[Expr] = field(default_factory=list)
    body: List[Stmt] = field(default_factory=list)


# --- Device and Stream Constructs ---

@dataclass
class DeviceDecl(Stmt):
    """Device declaration."""
    name: str
    type: str


@dataclass
class StreamDecl(Stmt):
    """Stream declaration."""
    name: str
    source: Expr
    sink: Optional[Expr] = None
