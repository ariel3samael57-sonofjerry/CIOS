//! Static shape checker for tensor operations.
//!
//! Rules:
//!   - `Tensor::matmul(a, b)` requires a: (M, K) and b: (K, N) —
//!     the inner dimensions must agree.
//!   - Tensor dims are tracked through `let` bindings (the common
//!     `let a = Tensor::zeros(2,3)` pattern), per function and per
//!     block scope.

use rept_ast::nodes::{Expr, Stmt};
use std::collections::HashMap;

#[derive(Debug, Default)]
pub struct TensorReport {
    pub errors: Vec<String>,
    pub tensors_seen: usize,
}

pub struct TensorChecker {
    report: TensorReport,
    // scope stack: name -> dims (rows, cols)
    scopes: Vec<HashMap<String, (usize, usize)>>,
}

impl TensorChecker {
    pub fn new() -> Self {
        Self { report: TensorReport::default(), scopes: vec![HashMap::new()] }
    }

    fn lookup(&self, name: &str) -> Option<(usize, usize)> {
        self.scopes.iter().rev().find_map(|m| m.get(name).copied())
    }

    fn bind(&mut self, name: &str, dims: (usize, usize)) {
        self.scopes.last_mut().unwrap().insert(name.to_string(), dims);
    }

    pub fn run(mut self, stmts: &[Stmt]) -> TensorReport {
        for s in stmts { self.check_stmt(s); }
        self.report
    }

    fn check_stmt(&mut self, s: &Stmt) {
        match s {
            Stmt::Let { name, value, .. } => {
                if let Some(dims) = self.tensor_dims(value) {
                    self.bind(name, dims);
                }
                self.check_expr(value);
            }
            Stmt::Fn { body, .. } => {
                self.scopes.push(HashMap::new());
                for s in body { self.check_stmt(s); }
                self.scopes.pop();
            }
            Stmt::If { cond, then, els } => {
                self.check_expr(cond);
                self.scopes.push(HashMap::new());
                for s in then { self.check_stmt(s); }
                self.scopes.pop();
                if let Some(e) = els {
                    self.scopes.push(HashMap::new());
                    for s in e { self.check_stmt(s); }
                    self.scopes.pop();
                }
            }
            Stmt::While { cond, body } => {
                self.check_expr(cond);
                self.scopes.push(HashMap::new());
                for s in body { self.check_stmt(s); }
                self.scopes.pop();
            }
            Stmt::For { iter, body, .. } => {
                self.check_expr(iter);
                self.scopes.push(HashMap::new());
                for s in body { self.check_stmt(s); }
                self.scopes.pop();
            }
            Stmt::Expr(e) => self.check_expr(e),
            _ => {}
        }
    }

    /// Dims of an expression that statically denotes a tensor:
    /// a literal `Tensor::zeros(m, n)` call, or an identifier bound to one.
    fn tensor_dims(&self, e: &Expr) -> Option<(usize, usize)> {
        match e {
            Expr::Call { callee, args, .. } => {
                if let Expr::Member { obj, name } = &**callee {
                    if matches!(&**obj, Expr::Ident(n) if n == "Tensor") && name == "zeros" {
                        if let (Some(Expr::Int(m)), Some(Expr::Int(n))) = (args.get(0), args.get(1)) {
                            if *m >= 0 && *n >= 0 {
                                return Some((*m as usize, *n as usize));
                            }
                        }
                    }
                }
                None
            }
            Expr::Ident(n) => self.lookup(n),
            _ => None,
        }
    }

    fn check_expr(&mut self, e: &Expr) {
        match e {
            Expr::Call { callee, args, .. } => {
                if let Expr::Member { obj, name } = &**callee {
                    if matches!(&**obj, Expr::Ident(n) if n == "Tensor") {
                        self.report.tensors_seen += 1;
                        if name == "matmul" {
                            // a: (M, K), b: (K, N): inner dims must agree
                            if let (Some(a), Some(b)) = (args.get(0), args.get(1)) {
                                if let (Some((_, k1)), Some((k2, _))) =
                                    (self.tensor_dims(a), self.tensor_dims(b))
                                {
                                    if k1 != k2 {
                                        self.report.errors.push(format!(
                                            "matmul inner dims mismatch: {} vs {}",
                                            k1, k2));
                                    }
                                }
                            }
                        }
                    }
                }
                for a in args { self.check_expr(a); }
            }
            Expr::FnLit { body, .. } => {
                self.scopes.push(HashMap::new());
                for s in body { self.check_stmt(s); }
                self.scopes.pop();
            }
            Expr::ArenaBlock { body } | Expr::ManualBlock { body } => {
                for s in body { self.check_stmt(s); }
            }
            _ => {}
        }
    }
}
