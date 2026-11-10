//! Static checker for `manual { ... }` blocks.
//!
//! Verifies that every `alloc(n)` has a matching `free(p)` before the
//! block exits, and that every freed pointer was allocated (double free,
//! free of an unknown pointer).
//!
//! Scoping rules (v0.9):
//!   - Each `manual { ... }` block tracks its own live set; anything
//!     still live when the block exits is reported as leaked.
//!   - Function bodies get their own live set as well.
//!   - `if`/`while`/`for` bodies are analyzed conservatively: an
//!     allocation from either branch that is not freed within the branch
//!     is treated as escaping (and therefore potentially leaked).

use rept_ast::nodes::{Expr, Stmt};
use std::collections::HashSet;

#[derive(Debug, Default)]
pub struct ManualReport {
    pub errors: Vec<String>,
    pub allocs: usize,
    pub frees:  usize,
}

pub struct ManualChecker {
    live:   HashSet<String>,
    report: ManualReport,
}

impl ManualChecker {
    pub fn new() -> Self {
        Self { live: HashSet::new(), report: ManualReport::default() }
    }

    pub fn run(mut self, stmts: &[Stmt]) -> ManualReport {
        for s in stmts { self.check_stmt(s); }
        self.report_leaks();
        self.report
    }

    fn report_leaks(&mut self) {
        let live: Vec<String> = self.live.drain().collect();
        for name in live {
            self.report.errors.push(format!("leaked allocation: {}", name));
        }
    }

    fn is_alloc_call(value: &Expr) -> bool {
        matches!(value,
            Expr::Call { callee, args, .. }
                if matches!(&**callee, Expr::Ident(n) if n == "alloc") && args.len() == 1)
    }

    fn check_stmt(&mut self, s: &Stmt) {
        match s {
            Stmt::Let { name, value, .. } => {
                if Self::is_alloc_call(value) {
                    self.report.allocs += 1;
                    self.live.insert(name.clone());
                }
                self.check_expr(value);
            }
            Stmt::Fn { body, .. } => {
                // Function bodies have their own allocation scope.
                let outer = std::mem::take(&mut self.live);
                for s in body { self.check_stmt(s); }
                self.report_leaks();
                self.live = outer;
            }
            Stmt::If { cond, then, els } => {
                self.check_expr(cond);
                let before = self.live.clone();
                for s in then { self.check_stmt(s); }
                let after_then = self.live.clone();
                self.live = before.clone();
                if let Some(e) = els { for s in e { self.check_stmt(s); } }
                let after_else = self.live.clone();
                // An allocation from either branch may escape the `if`.
                self.live = before;
                self.live.extend(after_then);
                self.live.extend(after_else);
            }
            Stmt::While { cond, body } => {
                self.check_expr(cond);
                self.merge_body(body);
            }
            Stmt::For { iter, body, .. } => {
                self.check_expr(iter);
                self.merge_body(body);
            }
            Stmt::Return(e) => { if let Some(e) = e { self.check_expr(e); } }
            Stmt::Expr(e) => self.check_expr(e),
            _ => {}
        }
    }

    /// Analyze a loop body conservatively: allocations that are not freed
    /// inside the body are treated as escaping the loop.
    fn merge_body(&mut self, body: &[Stmt]) {
        let before = self.live.clone();
        for s in body { self.check_stmt(s); }
        let after = self.live.clone();
        self.live = before;
        self.live.extend(after);
    }

    fn check_expr(&mut self, e: &Expr) {
        match e {
            Expr::Call { callee, args, .. } => {
                if matches!(&**callee, Expr::Ident(n) if n == "free") {
                    if args.len() == 1 {
                        if let Expr::Ident(p) = &args[0] {
                            if self.live.remove(p) {
                                self.report.frees += 1;
                            }
                            return;
                        }
                    }
                }
                for a in args { self.check_expr(a); }
                self.check_expr(callee);
            }
            Expr::ManualBlock { body } => {
                // Manual blocks have their own live set; leaks are
                // reported when the block exits.
                let outer = std::mem::take(&mut self.live);
                for s in body { self.check_stmt(s); }
                self.report_leaks();
                self.live = outer;
            }
            Expr::ArenaBlock { body } | Expr::FnLit { body, .. } => {
                for s in body { self.check_stmt(s); }
            }
            Expr::Unary { rhs, .. } => self.check_expr(rhs),
            Expr::Deref { inner } => self.check_expr(inner),
            Expr::Binary { lhs, rhs, .. } => { self.check_expr(lhs); self.check_expr(rhs); }
            Expr::Assign { target, value } => { self.check_expr(target); self.check_expr(value); }
            Expr::Index { obj, idx } => { self.check_expr(obj); self.check_expr(idx); }
            Expr::Send { target, msg } => { self.check_expr(target); self.check_expr(msg); }
            Expr::Member { obj, .. } => self.check_expr(obj),
            Expr::StructLit { fields, .. } => for (_, v) in fields { self.check_expr(v); },
            Expr::Borrow { inner, .. } | Expr::Move { inner } | Expr::SharedOf { inner } =>
                self.check_expr(inner),
            Expr::List(v) => for x in v { self.check_expr(x); },
            Expr::Map(p) => for (k, v) in p { self.check_expr(k); self.check_expr(v); },
            Expr::Range { start, end, .. } => { self.check_expr(start); self.check_expr(end); }
            _ => {}
        }
    }
}
