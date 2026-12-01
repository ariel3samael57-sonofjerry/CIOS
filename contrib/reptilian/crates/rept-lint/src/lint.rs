//! AST linter for Reptilian: correctness and style findings the
//! type/borrow/manual/arena/tensor checkers do not cover.
//!
//! Rules (default):
//! - `unused-let` / `unused-param` / `unused-loop-var`: a binding that
//!   is never read. Names starting with `_` (and the `self` parameter)
//!   are intentionally unused and exempt.
//! - `shadowed-binding`: a binding that hides an outer binding of the
//!   same name.
//! - `empty-fn` / `empty-handler`: a function or agent handler with an
//!   empty body.
//! - `unreachable-after-return`: statements after a `return` in the
//!   same block (they are not walked, so they produce no further
//!   findings).
//! - `constant-condition`: `if` / `while` with a literal boolean
//!   condition.
//! - `unused-fn`: a function whose name never appears anywhere in the
//!   file (as a call or a value). Entry points `main` and
//!   `kernel_main` are exempt, as are agent handlers (invoked by
//!   message dispatch, not by name).
//!
//! Strict-only rules (`--strict`):
//! - `untyped-fn`: a function missing a return-type annotation or any
//!   parameter annotation.
//!
//! The AST carries no source spans, so findings name the enclosing
//! scope (function, agent handler, closure, or top level) instead of
//! a line number.

use std::collections::{HashMap, HashSet};

use rept_ast::nodes::{Expr, Stmt};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Severity {
    Warning,
    Error,
}

#[derive(Debug, Clone)]
pub struct Finding {
    pub rule: &'static str,
    pub severity: Severity,
    pub context: String,
    pub message: String,
}

impl Finding {
    pub fn new(rule: &'static str, severity: Severity, context: String, message: String) -> Self {
        Finding { rule, severity, context, message }
    }

    /// An error-severity finding with no scope context (used by the
    /// CLI to surface `rept check` diagnostics as lint findings).
    pub fn error(rule: &'static str, message: String) -> Self {
        Finding { rule, severity: Severity::Error, context: String::new(), message }
    }

    /// Shared CIOS diagnostic code for this finding's rule
    /// (see `parity/DIAGNOSTICS.md`).
    pub fn code(&self) -> &'static str {
        match self.rule {
            "unused-let" => "REP1001",
            "unused-param" => "REP1002",
            "unused-loop-var" => "REP1003",
            "shadowed-binding" => "REP1004",
            "empty-fn" => "REP1005",
            "empty-handler" => "REP1006",
            "unreachable-after-return" => "REP1007",
            "constant-condition" => "REP1008",
            "unused-fn" => "REP1009",
            "untyped-fn" => "REP1010",
            "type-error" => "REP2001",
            "borrow-error" => "REP2002",
            "manual-error" => "REP2003",
            "arena-error" => "REP2004",
            "tensor-error" => "REP2005",
            _ => "REP1000",
        }
    }

    /// Render in the shared CIOS diagnostic shape `file: CODE: message`.
    ///
    /// The AST carries no source spans, so no `line:col` is available;
    /// the scope context is folded into the message when present.
    pub fn format(&self, path: &std::path::Path) -> String {
        if self.context.is_empty() {
            format!("{}: {}: {}", path.display(), self.code(), self.message)
        } else {
            format!(
                "{}: {}: {}: {}",
                path.display(),
                self.code(),
                self.context,
                self.message
            )
        }
    }
}

impl std::fmt::Display for Finding {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        let sev = match self.severity {
            Severity::Warning => "warning",
            Severity::Error => "error",
        };
        if self.context.is_empty() {
            write!(f, "{}[{}]: {}", sev, self.rule, self.message)
        } else {
            write!(f, "{}[{}] {}: {}", sev, self.rule, self.context, self.message)
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum BindingKind {
    Let,
    Param,
    LoopVar,
}

impl BindingKind {
    fn rule(self) -> &'static str {
        match self {
            BindingKind::Let => "unused-let",
            BindingKind::Param => "unused-param",
            BindingKind::LoopVar => "unused-loop-var",
        }
    }

    fn noun(self) -> &'static str {
        match self {
            BindingKind::Let => "let",
            BindingKind::Param => "param",
            BindingKind::LoopVar => "loop var",
        }
    }
}

#[derive(Debug)]
struct Binding {
    name: String,
    kind: BindingKind,
    context: String,
    used: bool,
}

#[derive(Debug)]
struct DefinedFn {
    name: String,
    is_method: bool,
    context: String,
}

struct Scope {
    /// Innermost binding index per name (for resolution).
    by_name: HashMap<String, usize>,
    /// Binding indices declared in this scope, in order (for the
    /// unused check when the scope closes).
    order: Vec<usize>,
}

impl Scope {
    fn new() -> Self {
        Scope { by_name: HashMap::new(), order: Vec::new() }
    }
}

pub struct Linter {
    strict: bool,
    findings: Vec<Finding>,
    scopes: Vec<Scope>,
    bindings: Vec<Binding>,
    context: Vec<String>,
    defined_fns: Vec<DefinedFn>,
    referenced_names: HashSet<String>,
    called_member_names: HashSet<String>,
}

impl Linter {
    pub fn new(strict: bool) -> Self {
        Linter {
            strict,
            findings: Vec::new(),
            scopes: Vec::new(),
            bindings: Vec::new(),
            context: Vec::new(),
            defined_fns: Vec::new(),
            referenced_names: HashSet::new(),
            called_member_names: HashSet::new(),
        }
    }

    pub fn run(mut self, stmts: &[Stmt]) -> Vec<Finding> {
        self.push_scope();
        self.walk_block(stmts);
        self.pop_scope();
        self.check_unused_fns();
        self.findings
    }

    // -- scopes and bindings --

    fn ctx(&self) -> String {
        if self.context.is_empty() {
            "at top level".to_string()
        } else {
            format!("in {}", self.context.join(" > "))
        }
    }

    fn push_scope(&mut self) {
        self.scopes.push(Scope::new());
    }

    fn pop_scope(&mut self) {
        let Some(scope) = self.scopes.pop() else { return };
        for idx in scope.order {
            let b = &self.bindings[idx];
            if !b.used && !b.name.starts_with('_') {
                self.findings.push(Finding::new(
                    b.kind.rule(),
                    Severity::Warning,
                    b.context.clone(),
                    format!("{} '{}' is never used", b.kind.noun(), b.name),
                ));
            }
        }
    }

    /// Declare a binding in the innermost scope. Reports
    /// `shadowed-binding` when the name is already bound in an
    /// enclosing scope (or the same scope).
    fn declare(&mut self, name: &str, kind: BindingKind, pre_used: bool) {
        if self.resolve(name).is_some() {
            let ctx = self.ctx();
            self.findings.push(Finding::new(
                "shadowed-binding",
                Severity::Warning,
                ctx,
                format!("{} '{}' shadows an outer binding", kind.noun(), name),
            ));
        }
        let idx = self.bindings.len();
        self.bindings.push(Binding {
            name: name.to_string(),
            kind,
            context: self.ctx(),
            used: pre_used,
        });
        let scope = self.scopes.last_mut().expect("no open scope");
        scope.by_name.insert(name.to_string(), idx);
        scope.order.push(idx);
    }

    fn resolve(&self, name: &str) -> Option<usize> {
        self.scopes.iter().rev().find_map(|s| s.by_name.get(name).copied())
    }

    fn use_name(&mut self, name: &str) {
        self.referenced_names.insert(name.to_string());
        if let Some(idx) = self.resolve(name) {
            self.bindings[idx].used = true;
        }
    }

    // -- statements --

    fn walk_block(&mut self, stmts: &[Stmt]) {
        let mut seen_return = false;
        for stmt in stmts {
            if seen_return {
                let ctx = self.ctx();
                self.findings.push(Finding::new(
                    "unreachable-after-return",
                    Severity::Warning,
                    ctx,
                    format!("{} statement after return is unreachable", stmt_kind(stmt)),
                ));
                continue;
            }
            if matches!(stmt, Stmt::Return(_)) {
                seen_return = true;
            }
            self.walk_stmt(stmt);
        }
    }

    fn walk_stmt(&mut self, stmt: &Stmt) {
        match stmt {
            Stmt::Let { name, value, .. } => {
                // The initializer cannot see the binding being defined.
                self.walk_expr(value);
                self.declare(name, BindingKind::Let, false);
            }
            Stmt::Fn { name, self_ty, params, ret, body, .. } => {
                self.defined_fns.push(DefinedFn {
                    name: name.clone(),
                    is_method: self_ty.is_some(),
                    context: self.ctx(),
                });
                if self.strict && (ret.is_none() || params.iter().any(|(_, ty)| ty.is_none())) {
                    let ctx = self.ctx();
                    self.findings.push(Finding::new(
                        "untyped-fn",
                        Severity::Warning,
                        ctx,
                        format!("fn '{}' is missing a return-type or parameter annotation", name),
                    ));
                }
                if body.is_empty() {
                    let ctx = self.ctx();
                    self.findings.push(Finding::new(
                        "empty-fn",
                        Severity::Warning,
                        ctx,
                        format!("fn '{}' has an empty body", name),
                    ));
                }
                self.context.push(format!("fn {}", name));
                self.push_scope();
                for (param, _) in params {
                    // `self` is conventional in methods; never flag it.
                    self.declare(param, BindingKind::Param, param == "self");
                }
                self.walk_block(body);
                self.pop_scope();
                self.context.pop();
            }
            Stmt::Agent { name, state, handlers } => {
                for (_, init) in state {
                    self.walk_expr(init);
                }
                for h in handlers {
                    if h.body.is_empty() {
                        let ctx = self.ctx();
                        self.findings.push(Finding::new(
                            "empty-handler",
                            Severity::Warning,
                            ctx,
                            format!("agent '{}' handler '{}' has an empty body", name, h.message),
                        ));
                    }
                    self.context.push(format!("agent {} handler '{}'", name, h.message));
                    self.push_scope();
                    // Handler params are part of the message shape;
                    // never flag them as unused, but declare them so
                    // shadowing still resolves correctly.
                    for param in &h.params {
                        self.declare(param, BindingKind::Param, true);
                    }
                    self.walk_block(&h.body);
                    self.pop_scope();
                    self.context.pop();
                }
            }
            Stmt::Struct { .. } => {}
            Stmt::If { cond, then, els } => {
                if let Expr::Bool(b) = cond {
                    let ctx = self.ctx();
                    self.findings.push(Finding::new(
                        "constant-condition",
                        Severity::Warning,
                        ctx,
                        format!("if with constant condition '{}'", b),
                    ));
                }
                self.walk_expr(cond);
                self.push_scope();
                self.walk_block(then);
                self.pop_scope();
                if let Some(els) = els {
                    self.push_scope();
                    self.walk_block(els);
                    self.pop_scope();
                }
            }
            Stmt::While { cond, body } => {
                if let Expr::Bool(b) = cond {
                    let ctx = self.ctx();
                    self.findings.push(Finding::new(
                        "constant-condition",
                        Severity::Warning,
                        ctx,
                        format!("while with constant condition '{}'", b),
                    ));
                }
                self.walk_expr(cond);
                self.push_scope();
                self.walk_block(body);
                self.pop_scope();
            }
            Stmt::For { var, iter, body } => {
                self.walk_expr(iter);
                self.push_scope();
                self.declare(var, BindingKind::LoopVar, false);
                self.walk_block(body);
                self.pop_scope();
            }
            Stmt::Return(expr) => {
                if let Some(expr) = expr {
                    self.walk_expr(expr);
                }
            }
            Stmt::Expr(expr) => self.walk_expr(expr),
        }
    }

    // -- expressions --

    fn walk_expr(&mut self, expr: &Expr) {
        match expr {
            Expr::Int(_) | Expr::Float(_) | Expr::Str(_) | Expr::Bool(_) | Expr::Nil => {}
            Expr::Ident(name) => self.use_name(name),
            Expr::List(items) => {
                for item in items {
                    self.walk_expr(item);
                }
            }
            Expr::Map(pairs) => {
                for (k, v) in pairs {
                    self.walk_expr(k);
                    self.walk_expr(v);
                }
            }
            Expr::Range { start, end, .. } => {
                self.walk_expr(start);
                self.walk_expr(end);
            }
            Expr::Unary { rhs, .. } => self.walk_expr(rhs),
            Expr::Binary { lhs, rhs, .. } => {
                self.walk_expr(lhs);
                self.walk_expr(rhs);
            }
            Expr::Assign { target, value } => {
                self.walk_expr(target);
                self.walk_expr(value);
            }
            Expr::Deref { inner } => self.walk_expr(inner),
            Expr::Call { callee, args, .. } => {
                // A call through a member (obj.method()) records the
                // method name; other callees are walked normally.
                if let Expr::Member { obj, name } = callee.as_ref() {
                    self.called_member_names.insert(name.clone());
                    self.walk_expr(obj);
                } else {
                    self.walk_expr(callee);
                }
                for arg in args {
                    self.walk_expr(arg);
                }
            }
            Expr::Member { obj, .. } => self.walk_expr(obj),
            Expr::Index { obj, idx } => {
                self.walk_expr(obj);
                self.walk_expr(idx);
            }
            Expr::Send { target, msg } => {
                self.walk_expr(target);
                self.walk_expr(msg);
            }
            Expr::Spawn { .. } => {}
            Expr::SpawnOn { addr, .. } => self.walk_expr(addr),
            Expr::FnLit { params, body, .. } => {
                self.context.push("closure".to_string());
                self.push_scope();
                for (param, _) in params {
                    self.declare(param, BindingKind::Param, param == "self");
                }
                self.walk_block(body);
                self.pop_scope();
                self.context.pop();
            }
            Expr::Borrow { inner, .. } | Expr::Move { inner } | Expr::SharedOf { inner } => {
                self.walk_expr(inner)
            }
            Expr::StructLit { fields, .. } => {
                for (_, value) in fields {
                    self.walk_expr(value);
                }
            }
            Expr::ManualBlock { body } | Expr::ArenaBlock { body } => {
                self.push_scope();
                self.walk_block(body);
                self.pop_scope();
            }
        }
    }

    // -- unused functions --

    fn check_unused_fns(&mut self) {
        for f in &self.defined_fns {
            if f.name == "main" || f.name == "kernel_main" {
                continue;
            }
            let used = if f.is_method {
                self.called_member_names.contains(&f.name)
            } else {
                self.referenced_names.contains(&f.name)
            };
            if !used {
                self.findings.push(Finding::new(
                    "unused-fn",
                    Severity::Warning,
                    f.context.clone(),
                    format!("fn '{}' is never used", f.name),
                ));
            }
        }
    }
}

fn stmt_kind(stmt: &Stmt) -> &'static str {
    match stmt {
        Stmt::Let { .. } => "let",
        Stmt::Fn { .. } => "fn",
        Stmt::Agent { .. } => "agent",
        Stmt::Struct { .. } => "struct",
        Stmt::If { .. } => "if",
        Stmt::While { .. } => "while",
        Stmt::For { .. } => "for",
        Stmt::Return(_) => "return",
        Stmt::Expr(_) => "expression",
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use rept_lexer::Lexer;
    use rept_parser::Parser;

    fn lint(src: &str) -> Vec<Finding> {
        lint_strict(src, false)
    }

    fn lint_strict(src: &str, strict: bool) -> Vec<Finding> {
        let toks = Lexer::new(src).tokenize().expect("lex");
        let stmts = Parser::new(toks).parse_program().expect("parse");
        Linter::new(strict).run(&stmts)
    }

    fn has_rule(findings: &[Finding], rule: &str) -> bool {
        findings.iter().any(|f| f.rule == rule)
    }

    fn count_rule(findings: &[Finding], rule: &str) -> usize {
        findings.iter().filter(|f| f.rule == rule).count()
    }

    #[test]
    fn unused_let_is_flagged() {
        let f = lint("fn f() -> Int {\n let x = 1\n 0\n}\nprint(f())\n");
        assert_eq!(count_rule(&f, "unused-let"), 1);
        assert!(f.iter().any(|x| x.message.contains("'x'")));
    }

    #[test]
    fn used_let_is_not_flagged() {
        let f = lint("let x = 1\nprint(x)\n");
        assert!(!has_rule(&f, "unused-let"));
    }

    #[test]
    fn underscore_let_is_exempt() {
        let f = lint("let _x = 1\n");
        assert!(f.is_empty());
    }

    #[test]
    fn shadowed_let_is_flagged() {
        // Note: `if c {` does not parse (the parser reads `c {` as a
        // struct literal), so the condition is a comparison.
        let f = lint("let c = true\nlet x = 1\nif c == true {\n let x = 2\n print(x)\n}\nprint(x)\n");
        assert_eq!(count_rule(&f, "shadowed-binding"), 1);
        assert_eq!(count_rule(&f, "unused-let"), 0);
    }

    #[test]
    fn unreachable_after_return_is_flagged() {
        let f = lint("fn f() -> Int {\n return 1\n print(\"dead\")\n}\nprint(f())\n");
        assert_eq!(count_rule(&f, "unreachable-after-return"), 1);
    }

    #[test]
    fn constant_if_condition_is_flagged() {
        let f = lint("if true {\n print(\"x\")\n}\n");
        assert_eq!(count_rule(&f, "constant-condition"), 1);
    }

    #[test]
    fn constant_while_condition_is_flagged() {
        let f = lint("while false {\n print(\"x\")\n}\n");
        assert_eq!(count_rule(&f, "constant-condition"), 1);
    }

    #[test]
    fn empty_fn_is_flagged() {
        let f = lint("fn f() -> Int {\n}\n");
        assert_eq!(count_rule(&f, "empty-fn"), 1);
    }

    #[test]
    fn empty_handler_is_flagged() {
        let f = lint("agent A {\n state = 0\n on Ping() {\n }\n}\n");
        assert_eq!(count_rule(&f, "empty-handler"), 1);
    }

    #[test]
    fn unused_fn_is_flagged() {
        let f = lint("fn helper() -> Int {\n 1\n}\nprint(\"hi\")\n");
        assert_eq!(count_rule(&f, "unused-fn"), 1);
    }

    #[test]
    fn called_fn_is_not_flagged() {
        let f = lint("fn helper() -> Int {\n 1\n}\nprint(helper())\n");
        assert!(!has_rule(&f, "unused-fn"));
    }

    #[test]
    fn fn_used_as_value_is_not_flagged() {
        let f = lint("fn helper() -> Int {\n 1\n}\nlet g = helper\nprint(g)\n");
        assert!(!has_rule(&f, "unused-fn"));
    }

    #[test]
    fn unused_param_is_flagged() {
        let f = lint("fn f(x: Int) -> Int {\n 0\n}\nprint(f(1))\n");
        assert_eq!(count_rule(&f, "unused-param"), 1);
    }

    #[test]
    fn self_param_is_exempt_and_method_call_counts() {
        let f = lint("struct Point {\n x: Int,\n y: Int\n}\nfn Point::sum(self) -> Int {\n self.x + self.y\n}\nfn main() {\n let p = Point { x: 3, y: 4 }\n print(p.sum())\n}\nmain()\n");
        assert!(!has_rule(&f, "unused-param"));
        assert!(!has_rule(&f, "unused-fn"));
    }

    #[test]
    fn untyped_fn_is_strict_only() {
        let src = "fn f(x) {\n print(x)\n}\nf(1)\n";
        assert!(!has_rule(&lint(src), "untyped-fn"));
        assert_eq!(count_rule(&lint_strict(src, true), "untyped-fn"), 1);
    }

    #[test]
    fn kernel_main_is_exempt_from_unused_fn() {
        let f = lint("fn kernel_main() -> Int {\n 0\n}\n");
        assert!(!has_rule(&f, "unused-fn"));
    }

    #[test]
    fn unused_loop_var_is_flagged() {
        let f = lint("for i in 0..10 {\n print(\"x\")\n}\n");
        assert_eq!(count_rule(&f, "unused-loop-var"), 1);
    }

    #[test]
    fn used_loop_var_is_not_flagged() {
        let f = lint("for i in 0..10 {\n print(i)\n}\n");
        assert!(!has_rule(&f, "unused-loop-var"));
    }

    #[test]
    fn closure_capture_marks_outer_param_used() {
        let f = lint("fn make_adder(n) {\n fn add(x) { x + n }\n add\n}\nlet add5 = make_adder(5)\nprint(add5(10))\n");
        assert!(!has_rule(&f, "unused-param"));
        assert!(!has_rule(&f, "unused-fn"));
    }

    #[test]
    fn finding_display_includes_rule_and_context() {
        let f = lint("let x = 1\n");
        assert_eq!(f.len(), 1);
        assert_eq!(
            f[0].to_string(),
            "warning[unused-let] at top level: let 'x' is never used"
        );
    }

    #[test]
    fn finding_format_uses_shared_diagnostic_shape() {
        let f = lint("let x = 1\n");
        assert_eq!(f.len(), 1);
        assert_eq!(f[0].code(), "REP1001");
        assert_eq!(
            f[0].format(std::path::Path::new("t.rep")),
            "t.rep: REP1001: at top level: let 'x' is never used"
        );
    }

    #[test]
    fn finding_format_without_context_omits_it() {
        let f = Finding::error("type-error", "mismatched types".to_string());
        assert_eq!(f.code(), "REP2001");
        assert_eq!(
            f.format(std::path::Path::new("t.rep")),
            "t.rep: REP2001: mismatched types"
        );
    }

    #[test]
    fn finding_code_covers_all_rules() {
        let cases = [
            ("unused-let", "REP1001"),
            ("unused-param", "REP1002"),
            ("unused-loop-var", "REP1003"),
            ("shadowed-binding", "REP1004"),
            ("empty-fn", "REP1005"),
            ("empty-handler", "REP1006"),
            ("unreachable-after-return", "REP1007"),
            ("constant-condition", "REP1008"),
            ("unused-fn", "REP1009"),
            ("untyped-fn", "REP1010"),
            ("type-error", "REP2001"),
            ("borrow-error", "REP2002"),
            ("manual-error", "REP2003"),
            ("arena-error", "REP2004"),
            ("tensor-error", "REP2005"),
            ("no-such-rule", "REP1000"),
        ];
        for (rule, code) in cases {
            let f = Finding::error(rule, String::new());
            assert_eq!(f.code(), code, "rule {rule}");
        }
    }
}
