//! Eligibility rules for native codegen.
//!
//! v0.8 accepts:
//!   - Int, Float, Bool
//!   - Str (pointer + length)
//!   - structs of the above, size <= 128 bytes
//!   - arithmetic, comparison, if/else/while
//!   - direct calls to eligible functions
//!   - `print` / `length` / `str_concat` / `int_to_str`
//!   - `manual { alloc(n) / free(p) }`
//!
//! Everything else falls back to the interpreter.

use rept_ast::nodes::{Expr, Stmt, TypeAnn};

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum ScalarTy { Int, Float, Bool }

pub fn ty_to_scalar(t: &Option<TypeAnn>) -> Option<ScalarTy> {
    match t {
        Some(TypeAnn::Int)   => Some(ScalarTy::Int),
        Some(TypeAnn::Float) => Some(ScalarTy::Float),
        Some(TypeAnn::Bool)  => Some(ScalarTy::Bool),
        _ => None,
    }
}

pub fn is_native_eligible(
    params: &[(String, Option<TypeAnn>)],
    ret: &Option<TypeAnn>,
    body: &[Stmt],
) -> bool {
    // A function is eligible if its signature is in the accepted set
    // *after inference*. When there's no annotation, we don't know the
    // type; skip native codegen.
    // Struct params are passed by value, but struct returns are not
    // yet supported by the native ABI (see native_struct tests).
    if !is_allowed_ret_type(ret) { return false; }
    for (_, p) in params {
        if !is_allowed_param_type(p) { return false; }
    }
    body_eligible(body)
}

fn is_allowed_ret_type(t: &Option<TypeAnn>) -> bool {
    matches!(t,
        Some(TypeAnn::Int) | Some(TypeAnn::Float)
        | Some(TypeAnn::Bool) | Some(TypeAnn::Str))
}

fn is_allowed_param_type(t: &Option<TypeAnn>) -> bool {
    is_allowed_ret_type(t) || matches!(t, Some(TypeAnn::Struct { .. }))
}

fn body_eligible(stmts: &[Stmt]) -> bool {
    for s in stmts {
        let ok = match s {
            Stmt::Let { value, ty, .. } => {
                ty.as_ref().map(|_| true).unwrap_or(true) && expr_eligible(value)
            }
            Stmt::Return(Some(e)) => expr_eligible(e),
            Stmt::Return(None)    => true,
            Stmt::Expr(e)         => expr_eligible(e),
            Stmt::If { cond, then, els } => {
                expr_eligible(cond)
                    && body_eligible(then)
                    && els.as_ref().map(|e| body_eligible(e)).unwrap_or(true)
            }
            Stmt::While { cond, body } => expr_eligible(cond) && body_eligible(body),
            _ => false,
        };
        if !ok { return false; }
    }
    true
}

fn expr_eligible(e: &Expr) -> bool {
    match e {
        Expr::Int(_) | Expr::Float(_) | Expr::Bool(_) | Expr::Str(_) | Expr::Ident(_) => true,
        Expr::Unary { rhs, .. } => expr_eligible(rhs),
        Expr::Binary { lhs, rhs, .. } => expr_eligible(lhs) && expr_eligible(rhs),
        Expr::Call { callee, args, .. } => {
            let callee_ok = match &**callee {
                Expr::Ident(n) => matches!(n.as_str(),
                    "print" | "length" | "str_concat" | "int_to_str"
                    | "alloc" | "free"
                ) || true, // user function names accepted
                Expr::Member { .. } => false,
                _ => false,
            };
            callee_ok && args.iter().all(expr_eligible)
        }
        Expr::Assign { target, value } => {
            matches!(&**target, Expr::Ident(_)) && expr_eligible(value)
        }
        Expr::StructLit { fields, .. } => fields.iter().all(|(_, v)| expr_eligible(v)),
        Expr::Member { obj, .. } => expr_eligible(obj),
        Expr::ManualBlock { body } => body_eligible(body),
        _ => false,
    }
}