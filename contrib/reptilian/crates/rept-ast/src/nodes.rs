#[derive(Debug, Clone, PartialEq)]
pub enum TypeAnn {
    Int, Float, Str, Bool, Nil, Any,
    List { elem: Option<Box<TypeAnn>> },
    Map  { key: Option<Box<TypeAnn>>, val: Option<Box<TypeAnn>> },
    Ref    { mutable: bool, inner: Box<TypeAnn> },
    Shared { inner: Box<TypeAnn> },
    Fn     { params: Vec<TypeAnn>, ret: Box<TypeAnn> },
    Struct { name: String, generics: Vec<TypeAnn> },
    Tensor { elem: Box<TypeAnn>, shape: Vec<usize> },
    Var    { name: String },
    Inferred,
}

#[derive(Debug, Clone)]
pub enum Expr {
    Int(i64),
    Float(f64),
    Str(String),
    Bool(bool),
    Nil,
    Ident(String),
    List(Vec<Expr>),
    Map(Vec<(Expr, Expr)>),
    Range { start: Box<Expr>, end: Box<Expr>, inclusive: bool },
    Unary  { op: UnOp, rhs: Box<Expr> },
    Binary { op: BinOp, lhs: Box<Expr>, rhs: Box<Expr> },
    Assign { target: Box<Expr>, value: Box<Expr> },
    Deref  { inner: Box<Expr> },
    Call   { callee: Box<Expr>, args: Vec<Expr>, type_args: Vec<TypeAnn> },
    Member { obj: Box<Expr>, name: String },
    Index  { obj: Box<Expr>, idx: Box<Expr> },
    Send   { target: Box<Expr>, msg: Box<Expr> },
    Spawn  { agent: String },
    SpawnOn { addr: Box<Expr>, agent: String },
    FnLit  { generics: Vec<String>, params: Vec<(String, Option<TypeAnn>)>, body: Vec<Stmt>, ret: Option<TypeAnn> },
    Borrow { mutable: bool, inner: Box<Expr> },
    Move   { inner: Box<Expr> },
    SharedOf { inner: Box<Expr> },
    StructLit { name: String, generics: Vec<TypeAnn>, fields: Vec<(String, Expr)> },
    ManualBlock { body: Vec<Stmt> },
    ArenaBlock { body: Vec<Stmt> },
}

#[derive(Debug, Clone, Copy)]
pub enum UnOp { Neg, Not, Deref }

#[derive(Debug, Clone, Copy)]
pub enum BinOp { Add, Sub, Mul, Div, Eq, Ne, Lt, Le, Gt, Ge, And, Or }

#[derive(Debug, Clone)]
pub enum Stmt {
    Let    { name: String, ty: Option<TypeAnn>, value: Expr },
    Fn     { name: String, self_ty: Option<String>,
             generics: Vec<String>,
             params: Vec<(String, Option<TypeAnn>)>,
             ret: Option<TypeAnn>, body: Vec<Stmt> },
    Agent  { name: String, state: Vec<(String, Expr)>, handlers: Vec<Handler> },
    Struct { name: String, generics: Vec<String>, fields: Vec<(String, TypeAnn)> },
    If     { cond: Expr, then: Vec<Stmt>, els: Option<Vec<Stmt>> },
    While  { cond: Expr, body: Vec<Stmt> },
    For    { var: String, iter: Expr, body: Vec<Stmt> },
    Return(Option<Expr>),
    Expr(Expr),
}

#[derive(Debug, Clone)]
pub struct Handler {
    pub message: String,
    pub params:  Vec<String>,
    pub body:    Vec<Stmt>,
}