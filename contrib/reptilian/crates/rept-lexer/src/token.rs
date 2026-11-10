#[derive(Debug, Clone, PartialEq)]
pub enum Token {
    Int(i64),
    Float(f64),
    Str(String),
    Ident(String),

    Let, Fn, Agent, On, State, Spawn, SpawnOn, SelfKw, Receive,
    If, Else, While, For, In, Return,
    True, False, Nil, And, Or, Not,
    Struct, Move, Shared, Manual, Arena, Tensor,

    TyInt, TyFloat, TyStr, TyBool, TyNil, TyAny, TyTensor,

    LParen, RParen, LBrace, RBrace, LBracket, RBracket,
    Comma, Colon, ColonColon, Dot, Bang, Assign, Semi,
    Arrow, DotDot, DotDotEq,
    Plus, Minus, Star, Slash, Amp,
    EqEq, NotEq, Lt, Le, Gt, Ge,

    Eof,
}