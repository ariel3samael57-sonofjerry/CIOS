//! Static checker for `arena { ... }` blocks.
//!
//! Rules:
//!   - `arena.alloc(n)` must be inside an `arena { ... }` block.
//!   - `arena.reset()` must be inside an `arena { ... }` block.
//!   - `free(...)` on an arena pointer is an error (arenas free in bulk).
//!   - An arena block is not required to call `reset` — the runtime
//!     does it on exit — but calling `reset` explicitly is allowed
//!     and is checked for balance.
//!
//! Pointers bound with `let p = arena.alloc(n)` are tracked so that a
//! later `free(p)` is diagnosed as freeing arena memory.

use rept_ast::nodes::{Expr, Stmt};
use std::collections::HashSet;

#[derive(Debug, Default)]
pub struct ArenaReport {
    pub errors: Vec<String>,
    pub allocs: usize,
    pub resets: usize,
}

pub struct ArenaChecker {
    depth: usize,
    arena_ptrs: HashSet<String>,
    report: ArenaReport,
}

impl ArenaChecker {
    pub fn new() -> Self {
        Self { depth: 0, arena_ptrs: HashSet::new(), report: ArenaReport::default() }
    }

    pub fn run(mut self, stmts: &[Stmt]) -> ArenaReport {
        for s in stmts { self.check_stmt(s); }
        self.report
    }

    fn is_arena_member_call(value: &Expr) -> Option<&String> {
        match value {
            Expr::Call { callee, .. } => match &**callee {
                Expr::Member { obj, name }
                    if matches!(&**obj, Expr::Ident(n) if n == "arena") && name == "alloc" =>
                    Some(name),
                _ => None,
            },
            _ => None,
        }
    }

    fn check_stmt(&mut self, s: &Stmt) {
        match s {
            Stmt::Let { name, value, .. } => {
                if Self::is_arena_member_call(value).is_some() {
                    self.arena_ptrs.insert(name.clone());
                }
                self.check_expr(value);
            }
            Stmt::Fn { body, .. } => {
                // Function bodies keep the enclosing arena depth (the
                // runtime may inline them inside a block) but track
                // their own arena pointers conservatively.
                let outer = std::mem::take(&mut self.arena_ptrs);
                for s in body { self.check_stmt(s); }
                self.arena_ptrs = outer;
            }
            Stmt::If { cond, then, els } => {
                self.check_expr(cond);
                for s in then { self.check_stmt(s); }
                if let Some(e) = els { for s in e { self.check_stmt(s); } }
            }
            Stmt::While { cond, body } => {
                self.check_expr(cond);
                for s in body { self.check_stmt(s); }
            }
            Stmt::For { iter, body, .. } => {
                self.check_expr(iter);
                for s in body { self.check_stmt(s); }
            }
            Stmt::Return(e) => { if let Some(e) = e { self.check_expr(e); } }
            Stmt::Expr(e) => self.check_expr(e),
            _ => {}
        }
    }

    fn check_expr(&mut self, e: &Expr) {
        match e {
            Expr::ArenaBlock { body } => {
                self.depth += 1;
                for s in body { self.check_stmt(s); }
                self.depth -= 1;
            }
            Expr::Call { callee, args, .. } => {
                if let Expr::Member { obj, name } = &**callee {
                    if matches!(&**obj, Expr::Ident(n) if n == "arena") {
                        match name.as_str() {
                            "alloc" => {
                                if self.depth == 0 {
                                    self.report.errors.push(
                                        "arena.alloc used outside `arena { ... }`".into());
                                }
                                self.report.allocs += 1;
                            }
                            "reset" => {
                                if self.depth == 0 {
                                    self.report.errors.push(
                                        "arena.reset used outside `arena { ... }`".into());
                                }
                                self.report.resets += 1;
                            }
                            _ => {}
                        }
                    }
                }
                if let Expr::Ident(n) = &**callee {
                    if n == "free" {
                        if let Some(arg) = args.first() {
                            // free(arena.alloc(...)) — direct call on arena memory
                            if let Expr::Call { callee: ic, .. } = arg {
                                if let Expr::Member { name, .. } = &**ic {
                                    if name == "alloc" {
                                        self.report.errors.push(
                                            "cannot free an arena allocation individually; the arena frees in bulk".into());
                                    }
                                }
                            }
                            // free(p) where p is a tracked arena pointer
                            if let Expr::Ident(p) = arg {
                                if self.arena_ptrs.contains(p) {
                                    self.report.errors.push(
                                        "cannot free an arena allocation individually; the arena frees in bulk".into());
                                }
                            }
                        }
                    }
                }
                for a in args { self.check_expr(a); }
            }
            Expr::Unary { rhs, .. } => self.check_expr(rhs),
            Expr::Deref { inner } => self.check_expr(inner),
            Expr::Binary { lhs, rhs, .. } => { self.check_expr(lhs); self.check_expr(rhs); }
            Expr::Assign { target, value } => { self.check_expr(target); self.check_expr(value); }
            Expr::Index { obj, idx } => { self.check_expr(obj); self.check_expr(idx); }
            Expr::Send { target, msg } => { self.check_expr(target); self.check_expr(msg); }
            Expr::Member { obj, .. } => self.check_expr(obj),
            Expr::StructLit { fields, .. } => for (_, v) in fields { self.check_expr(v); },
            Expr::ManualBlock { body } => for s in body { self.check_stmt(s); },
            Expr::FnLit { body, .. } => for s in body { self.check_stmt(s); },
            Expr::Borrow { inner, .. } | Expr::Move { inner } | Expr::SharedOf { inner } =>
                self.check_expr(inner),
            Expr::List(v) => for x in v { self.check_expr(x); },
            Expr::Map(p) => for (k, v) in p { self.check_expr(k); self.check_expr(v); },
            Expr::Range { start, end, .. } => { self.check_expr(start); self.check_expr(end); }
            _ => {}
        }
    }
}
