use rept_ast::nodes::{BinOp, Expr, Stmt, TypeAnn, UnOp};

pub struct Printer {
    out: String,
    indent: usize,
}

impl Printer {
    pub fn new() -> Self { Self { out: String::new(), indent: 0 } }

    pub fn format(mut self, stmts: &[Stmt]) -> String {
        for s in stmts { self.stmt(s); }
        if !self.out.ends_with('\n') { self.out.push('\n'); }
        self.out
    }

    fn pad(&mut self) {
        for _ in 0..self.indent { self.out.push_str("    "); }
    }

    fn stmt(&mut self, s: &Stmt) {
        match s {
            Stmt::Let { name, ty, value } => {
                self.pad();
                self.out.push_str("let ");
                self.out.push_str(name);
                if let Some(t) = ty {
                    if !matches!(t, TypeAnn::Inferred) {
                        self.out.push_str(": ");
                        self.ty(t);
                    }
                }
                self.out.push_str(" = ");
                self.expr(value);
                self.out.push('\n');
            }
            Stmt::Fn { name, self_ty, generics, params, ret, body } => {
                self.pad();
                self.out.push_str("fn ");
                if let Some(t) = self_ty { self.out.push_str(t); self.out.push_str("::"); }
                self.out.push_str(name);
                if !generics.is_empty() {
                    self.out.push('<');
                    for (i, g) in generics.iter().enumerate() {
                        if i > 0 { self.out.push_str(", "); }
                        self.out.push_str(g);
                    }
                    self.out.push('>');
                }
                self.out.push('(');
                for (i, (p, t)) in params.iter().enumerate() {
                    if i > 0 { self.out.push_str(", "); }
                    self.out.push_str(p);
                    if let Some(t) = t {
                        if !matches!(t, TypeAnn::Inferred) {
                            self.out.push_str(": ");
                            self.ty(t);
                        }
                    }
                }
                self.out.push(')');
                if let Some(t) = ret {
                    if !matches!(t, TypeAnn::Inferred) {
                        self.out.push_str(" -> ");
                        self.ty(t);
                    }
                }
                self.out.push_str(" {\n");
                self.indent += 1;
                for s in body { self.stmt(s); }
                self.indent -= 1;
                self.pad();
                self.out.push_str("}\n");
            }
            Stmt::Struct { name, generics, fields } => {
                self.pad();
                self.out.push_str("struct ");
                self.out.push_str(name);
                if !generics.is_empty() {
                    self.out.push('<');
                    for (i, g) in generics.iter().enumerate() {
                        if i > 0 { self.out.push_str(", "); }
                        self.out.push_str(g);
                    }
                    self.out.push('>');
                }
                self.out.push_str(" {\n");
                self.indent += 1;
                for (i, (f, t)) in fields.iter().enumerate() {
                    self.pad();
                    self.out.push_str(f);
                    self.out.push_str(": ");
                    self.ty(t);
                    if i + 1 < fields.len() { self.out.push(','); }
                    self.out.push('\n');
                }
                self.indent -= 1;
                self.pad();
                self.out.push_str("}\n");
            }
            Stmt::Agent { name, state, handlers } => {
                self.pad();
                self.out.push_str("agent ");
                self.out.push_str(name);
                self.out.push_str(" {\n");
                self.indent += 1;
                for (k, v) in state {
                    self.pad();
                    self.out.push_str(k);
                    self.out.push_str(" = ");
                    self.expr(v);
                    self.out.push('\n');
                }
                for h in handlers {
                    self.pad();
                    self.out.push_str("on ");
                    self.out.push_str(&h.message);
                    self.out.push('(');
                    for (i, p) in h.params.iter().enumerate() {
                        if i > 0 { self.out.push_str(", "); }
                        self.out.push_str(p);
                    }
                    self.out.push_str(") {\n");
                    self.indent += 1;
                    for s in &h.body { self.stmt(s); }
                    self.indent -= 1;
                    self.pad();
                    self.out.push_str("}\n");
                }
                self.indent -= 1;
                self.pad();
                self.out.push_str("}\n");
            }
            Stmt::If { cond, then, els } => {
                self.pad();
                self.out.push_str("if ");
                self.expr(cond);
                self.out.push_str(" {\n");
                self.indent += 1;
                for s in then { self.stmt(s); }
                self.indent -= 1;
                self.pad();
                self.out.push('}');
                if let Some(e) = els {
                    self.out.push_str(" else {\n");
                    self.indent += 1;
                    for s in e { self.stmt(s); }
                    self.indent -= 1;
                    self.pad();
                    self.out.push('}');
                }
                self.out.push('\n');
            }
            Stmt::While { cond, body } => {
                self.pad();
                self.out.push_str("while ");
                self.expr(cond);
                self.out.push_str(" {\n");
                self.indent += 1;
                for s in body { self.stmt(s); }
                self.indent -= 1;
                self.pad();
                self.out.push_str("}\n");
            }
            Stmt::For { var, iter, body } => {
                self.pad();
                self.out.push_str("for ");
                self.out.push_str(var);
                self.out.push_str(" in ");
                self.expr(iter);
                self.out.push_str(" {\n");
                self.indent += 1;
                for s in body { self.stmt(s); }
                self.indent -= 1;
                self.pad();
                self.out.push_str("}\n");
            }
            Stmt::Return(e) => {
                self.pad();
                self.out.push_str("return");
                if let Some(e) = e { self.out.push(' '); self.expr(e); }
                self.out.push('\n');
            }
            Stmt::Expr(e) => {
                self.pad();
                self.expr(e);
                self.out.push('\n');
            }
        }
    }

    fn ty(&mut self, t: &TypeAnn) {
        match t {
            TypeAnn::Int   => self.out.push_str("Int"),
            TypeAnn::Float => self.out.push_str("Float"),
            TypeAnn::Str   => self.out.push_str("Str"),
            TypeAnn::Bool  => self.out.push_str("Bool"),
            TypeAnn::Nil   => self.out.push_str("Nil"),
            TypeAnn::Any   => self.out.push_str("Any"),
            TypeAnn::Inferred => {}
            TypeAnn::List { elem } => {
                self.out.push_str("List");
                if let Some(e) = elem { self.out.push('<'); self.ty(e); self.out.push('>'); }
            }
            TypeAnn::Map { key, val } => {
                self.out.push_str("Map");
                if let (Some(k), Some(v)) = (key, val) {
                    self.out.push('<'); self.ty(k); self.out.push_str(", "); self.ty(v); self.out.push('>');
                }
            }
            TypeAnn::Struct { name, generics } => {
                self.out.push_str(name);
                if !generics.is_empty() {
                    self.out.push('<');
                    for (i, g) in generics.iter().enumerate() {
                        if i > 0 { self.out.push_str(", "); }
                        self.ty(g);
                    }
                    self.out.push('>');
                }
            }
            TypeAnn::Tensor { elem, shape } => {
                self.out.push_str("Tensor<");
                self.ty(elem);
                self.out.push_str(", (");
                for (i, d) in shape.iter().enumerate() {
                    if i > 0 { self.out.push_str(", "); }
                    self.out.push_str(&d.to_string());
                }
                self.out.push_str(")>");
            }
            TypeAnn::Var { name } => self.out.push_str(name),
            TypeAnn::Ref { mutable, inner } => {
                self.out.push('&');
                if *mutable { self.out.push_str("mut "); }
                self.ty(inner);
            }
            TypeAnn::Shared { inner } => {
                self.out.push_str("shared(");
                self.ty(inner);
                self.out.push(')');
            }
            TypeAnn::Fn { params, ret } => {
                self.out.push_str("fn(");
                for (i, p) in params.iter().enumerate() {
                    if i > 0 { self.out.push_str(", "); }
                    self.ty(p);
                }
                self.out.push_str(") -> ");
                self.ty(ret);
            }
        }
    }

    fn expr(&mut self, e: &Expr) {
        match e {
            Expr::Int(i)   => self.out.push_str(&i.to_string()),
            Expr::Float(f) => self.out.push_str(&f.to_string()),
            Expr::Str(s)   => { self.out.push('"'); self.out.push_str(&s.replace('\\', "\\\\").replace('"', "\\\"")); self.out.push('"'); }
            Expr::Bool(b)  => self.out.push_str(if *b { "true" } else { "false" }),
            Expr::Nil      => self.out.push_str("nil"),
            Expr::Ident(n) => self.out.push_str(n),
            Expr::List(v)  => {
                self.out.push('[');
                for (i, x) in v.iter().enumerate() {
                    if i > 0 { self.out.push_str(", "); }
                    self.expr(x);
                }
                self.out.push(']');
            }
            Expr::Map(p) => {
                self.out.push('{');
                for (i, (k, v)) in p.iter().enumerate() {
                    if i > 0 { self.out.push_str(", "); }
                    self.expr(k);
                    self.out.push_str(": ");
                    self.expr(v);
                }
                self.out.push('}');
            }
            Expr::Range { start, end, inclusive } => {
                self.expr(start);
                self.out.push_str(if *inclusive { "..=" } else { ".." });
                self.expr(end);
            }
            Expr::Unary { op, rhs } => {
                match op {
                    UnOp::Neg   => self.out.push('-'),
                    UnOp::Not   => self.out.push_str("not "),
                    UnOp::Deref => self.out.push('*'),
                }
                self.expr(rhs);
            }
            Expr::Deref { inner } => { self.out.push('*'); self.expr(inner); }
            Expr::Binary { op, lhs, rhs } => {
                self.expr(lhs);
                self.out.push(' ');
                self.out.push_str(match op {
                    BinOp::Add => "+", BinOp::Sub => "-", BinOp::Mul => "*",
                    BinOp::Div => "/", BinOp::Eq => "==", BinOp::Ne => "!=",
                    BinOp::Lt => "<", BinOp::Le => "<=", BinOp::Gt => ">",
                    BinOp::Ge => ">=", BinOp::And => "and", BinOp::Or => "or",
                });
                self.out.push(' ');
                self.expr(rhs);
            }
            Expr::Assign { target, value } => {
                self.expr(target);
                self.out.push_str(" = ");
                self.expr(value);
            }
            Expr::Call { callee, args, type_args } => {
                self.expr(callee);
                if !type_args.is_empty() {
                    self.out.push('<');
                    for (i, t) in type_args.iter().enumerate() {
                        if i > 0 { self.out.push_str(", "); }
                        self.ty(t);
                    }
                    self.out.push('>');
                }
                self.out.push('(');
                for (i, a) in args.iter().enumerate() {
                    if i > 0 { self.out.push_str(", "); }
                    self.expr(a);
                }
                self.out.push(')');
            }
            Expr::Member { obj, name } => { self.expr(obj); self.out.push('.'); self.out.push_str(name); }
            Expr::Index { obj, idx } => { self.expr(obj); self.out.push('['); self.expr(idx); self.out.push(']'); }
            Expr::Send { target, msg } => { self.expr(target); self.out.push_str(" ! "); self.expr(msg); }
            Expr::Spawn { agent } => { self.out.push_str("spawn "); self.out.push_str(agent); self.out.push_str("()"); }
            Expr::SpawnOn { addr, agent } => {
                self.out.push_str("spawn_on("); self.expr(addr); self.out.push_str(", "); self.out.push_str(agent); self.out.push_str("())");
            }
            Expr::FnLit { generics, params, body, ret } => {
                self.out.push_str("fn");
                if !generics.is_empty() {
                    self.out.push('<');
                    for (i, g) in generics.iter().enumerate() {
                        if i > 0 { self.out.push_str(", "); }
                        self.out.push_str(g);
                    }
                    self.out.push('>');
                }
                self.out.push('(');
                for (i, (p, t)) in params.iter().enumerate() {
                    if i > 0 { self.out.push_str(", "); }
                    self.out.push_str(p);
                    if let Some(t) = t {
                        if !matches!(t, TypeAnn::Inferred) { self.out.push_str(": "); self.ty(t); }
                    }
                }
                self.out.push(')');
                if let Some(t) = ret { self.out.push_str(" -> "); self.ty(t); }
                self.out.push_str(" {\n");
                self.indent += 1;
                for s in body { self.stmt(s); }
                self.indent -= 1;
                self.pad();
                self.out.push('}');
            }
            Expr::Borrow { mutable, inner } => {
                self.out.push('&'); if *mutable { self.out.push_str("mut "); } self.expr(inner);
            }
            Expr::Move { inner } => { self.out.push_str("move "); self.expr(inner); }
            Expr::SharedOf { inner } => { self.out.push_str("shared("); self.expr(inner); self.out.push(')'); }
            Expr::StructLit { name, generics, fields } => {
                self.out.push_str(name);
                if !generics.is_empty() {
                    self.out.push('<');
                    for (i, t) in generics.iter().enumerate() {
                        if i > 0 { self.out.push_str(", "); }
                        self.ty(t);
                    }
                    self.out.push('>');
                }
                self.out.push_str(" { ");
                for (i, (k, v)) in fields.iter().enumerate() {
                    if i > 0 { self.out.push_str(", "); }
                    self.out.push_str(k); self.out.push_str(": "); self.expr(v);
                }
                self.out.push_str(" }");
            }
            Expr::ManualBlock { body } => {
                self.out.push_str("manual {\n");
                self.indent += 1;
                for s in body { self.stmt(s); }
                self.indent -= 1;
                self.pad();
                self.out.push('}');
            }
            Expr::ArenaBlock { body } => {
                self.out.push_str("arena {\n");
                self.indent += 1;
                for s in body { self.stmt(s); }
                self.indent -= 1;
                self.pad();
                self.out.push('}');
            }
        }
    }
}