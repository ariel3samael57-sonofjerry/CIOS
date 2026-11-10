use std::collections::HashMap;

use rept_ast::nodes::{BinOp, Expr, Stmt, UnOp, TypeAnn};
use crate::infer::InferState;
use crate::scheme::Scheme;
use crate::ty::Ty;

#[derive(Debug, Default)]
pub struct Report {
    pub total:  usize,
    pub typed:  usize,
    pub errors: Vec<String>,
    pub inferred_lets:    Vec<(String, Ty)>,
    pub inferred_fns:     Vec<(String, Ty)>,
    pub inferred_params:  Vec<(String, String, Ty)>,
}

impl Report {
    pub fn coverage(&self) -> f64 {
        if self.total == 0 { 1.0 } else { self.typed as f64 / self.total as f64 }
    }
    pub fn is_strict_ok(&self) -> bool {
        self.errors.is_empty() && (self.coverage() - 1.0).abs() < f64::EPSILON
    }
}

/// Runtime builtins (see rept-runtime/src/eval.rs). Registering them
/// keeps `print` and friends fully typed in strict mode. `print` is
/// variadic — its Call arm is special-cased accordingly.
fn builtin_env() -> HashMap<String, Scheme> {
    let fn_of = |params: Vec<Ty>, ret: Ty| Scheme::mono(Ty::Fn {
        params, ret: Box::new(ret),
    });
    let mut env = HashMap::new();
    env.insert("print".into(),   fn_of(vec![Ty::Any], Ty::Nil));
    env.insert("length".into(),  fn_of(vec![Ty::Any], Ty::Int));
    env.insert("alloc".into(),   fn_of(vec![Ty::Int], Ty::Any));
    env.insert("free".into(),   fn_of(vec![Ty::Any], Ty::Nil));
    env.insert("receive".into(), fn_of(vec![], Ty::Any));
    env.insert("arena".into(),   fn_of(vec![Ty::Any], Ty::Any));
    env.insert("self".into(),    Scheme::mono(Ty::Any));
    env
}

pub struct Checker {
    env:        HashMap<String, Scheme>,
    structs:    HashMap<String, (Vec<String>, HashMap<String, Ty>)>,
    methods:    HashMap<(String, String), Scheme>,
    generics:   Vec<String>,
    infer:      InferState,
    report:     Report,
}

impl Checker {
    pub fn new() -> Self {
        Self {
            env: builtin_env(),
            structs: HashMap::new(),
            methods: HashMap::new(),
            generics: Vec::new(),
            infer: InferState::new(),
            report: Report::default(),
        }
    }

    pub fn run(mut self, stmts: &[Stmt]) -> Report {
        for s in stmts { self.check_stmt(s); }
        self.report
    }

    fn tick(&mut self, typed: bool) {
        self.report.total += 1;
        if typed { self.report.typed += 1; }
    }

    fn generalize(&mut self, t: Ty, scope: &[u32]) -> Scheme {
        let mut fm = Scheme::mono(t.clone()).free_metas();
        for s in scope { fm.remove(s); }
        let vars: Vec<u32> = fm.into_iter().collect();
        Scheme { vars, body: t }
    }

    fn instantiate(&mut self, s: &Scheme) -> Ty {
        if s.vars.is_empty() { return s.body.clone(); }
        let subs: HashMap<u32, Ty> = s.vars.iter()
            .map(|v| (*v, self.infer.fresh()))
            .collect();
        subst(&s.body, &subs)
    }

    fn scope_metas(&self) -> Vec<u32> { (0..self.infer.next_id()).collect() }

    fn check_stmt(&mut self, s: &Stmt) {
        match s {
            Stmt::Let { name, ty, value } => {
                let vty = self.check_expr(value);
                let vty = self.infer.resolve(&vty);
                self.tick(true);
                let bound = match ty {
                    Some(TypeAnn::Inferred) | None => vty.clone(),
                    Some(ann) => {
                        let want = Ty::from_ann(ann);
                        if let Err(e) = self.infer.unify(&want, &vty) {
                            self.report.errors.push(format!(
                                "let {}: annotated {:?} but initializer is {:?} ({})",
                                name, want, vty, e));
                        }
                        want
                    }
                };
                let scope = self.scope_metas();
                let scheme = self.generalize(bound.clone(), &scope);
                self.env.insert(name.clone(), scheme);
                self.report.inferred_lets.push((name.clone(), bound));
            }
            Stmt::Fn { name, self_ty, generics, params, ret, body } => {
                let saved_generics = self.generics.clone();
                self.generics.extend(generics.iter().cloned());
                // Builtins remain visible inside function bodies; local
                // bindings and the function's own predeclaration overlay them.
                let mut inner: HashMap<String, Scheme> = builtin_env();
                if let Some(t) = self_ty {
                    inner.insert("self".into(), Scheme::mono(Ty::Struct {
                        name: t.clone(),
                        generics: generics.iter().map(|g| Ty::Var { name: g.clone() }).collect(),
                    }));
                }
                let mut param_tys: Vec<(String, Ty)> = Vec::new();
                for (p, ann) in params {
                    let t = match ann {
                        Some(TypeAnn::Inferred) | None => self.infer.fresh(),
                        Some(a) => Ty::from_ann(a),
                    };
                    inner.insert(p.clone(), Scheme::mono(t.clone()));
                    param_tys.push((p.clone(), t));
                }
                let ret_ty = match ret {
                    None => self.infer.fresh(),
                    Some(TypeAnn::Inferred) => self.infer.fresh(),
                    Some(a) => Ty::from_ann(a),
                };
                // Pre-declare the function so self-recursive calls inside
                // its own body resolve to a known type (otherwise the
                // callee identifier would be untyped for coverage).
                let predecl = Scheme::mono(Ty::Fn {
                    params: param_tys.iter().map(|(_, t)| t.clone()).collect(),
                    ret: Box::new(ret_ty.clone()),
                });
                match self_ty.clone() {
                    Some(t) => { self.methods.insert((t, name.clone()), predecl); }
                    None    => { inner.insert(name.clone(), predecl); }
                }
                let saved_env = std::mem::replace(&mut self.env, inner);
                let body_ty = self.check_block(body, &ret_ty);
                let _ = self.infer.unify(&ret_ty, &body_ty);
                self.env = saved_env;

                let ret_resolved = self.infer.resolve(&ret_ty);
                let pty: Vec<Ty> = param_tys.iter().map(|(_, t)| self.infer.resolve(t)).collect();
                let ft = Ty::Fn { params: pty.clone(), ret: Box::new(ret_resolved.clone()) };

                let scope = self.scope_metas();
                let scheme = self.generalize(ft.clone(), &scope);

                if let Some(t) = self_ty {
                    self.methods.insert((t.clone(), name.clone()), scheme);
                } else {
                    self.env.insert(name.clone(), scheme);
                }
                // A function signature is fully typed when every param is
                // annotated and the return type is either annotated or
                // was inferred to a concrete type (e.g. `fn main()` -> Nil).
                self.tick(params.iter().all(|(_, a)| {
                    !matches!(a, Some(TypeAnn::Inferred) | None)
                }) && (is_concrete(&ret_resolved)
                    || !matches!(ret, None | Some(TypeAnn::Inferred))));
                self.report.inferred_fns.push((name.clone(), ft.clone()));
                for (i, (pname, _)) in param_tys.iter().enumerate() {
                    self.report.inferred_params.push((
                        name.clone(), pname.clone(), self.infer.resolve(&pty[i]),
                    ));
                }
                self.generics = saved_generics;
            }
            Stmt::Struct { name, generics, fields } => {
                let saved = self.generics.clone();
                self.generics.extend(generics.iter().cloned());
                let mut fm = HashMap::new();
                for (fname, ty) in fields {
                    fm.insert(fname.clone(), Ty::from_ann(ty));
                }
                self.structs.insert(name.clone(), (generics.clone(), fm));
                self.env.insert(name.clone(), Scheme::mono(Ty::Struct {
                    name: name.clone(),
                    generics: generics.iter().map(|g| Ty::Var { name: g.clone() }).collect(),
                }));
                self.tick(true);
                self.generics = saved;
            }
            Stmt::Agent { .. } => {}
            Stmt::If { cond, then, els } => {
                self.check_expr(cond);
                for s in then { self.check_stmt(s); }
                if let Some(e) = els { for s in e { self.check_stmt(s); } }
            }
            Stmt::While { cond, body } => {
                self.check_expr(cond);
                for s in body { self.check_stmt(s); }
            }
            Stmt::For { var, iter, body } => {
                let ity = self.check_expr(iter);
                let elem = match ity {
                    Ty::List(Some(e)) => *e,
                    _ => Ty::Int,
                };
                self.env.insert(var.clone(), Scheme::mono(elem));
                for s in body { self.check_stmt(s); }
            }
            Stmt::Return(e) => { if let Some(e) = e { self.check_expr(e); } }
            Stmt::Expr(e) => { self.check_expr(e); }
        }
    }

    fn check_block(&mut self, stmts: &[Stmt], ret_ty: &Ty) -> Ty {
        let mut last = Ty::Nil;
        for s in stmts {
            if let Stmt::Return(Some(e)) = s {
                let t = self.check_expr(e);
                let _ = self.infer.unify(ret_ty, &t);
                return Ty::Nil;
            }
            if let Stmt::Expr(e) = s {
                last = self.check_expr(e);
            } else {
                self.check_stmt(s);
            }
        }
        last
    }

    fn check_expr(&mut self, e: &Expr) -> Ty {
        match e {
            Expr::Int(_)   => { self.tick(true);  Ty::Int }
            Expr::Float(_) => { self.tick(true);  Ty::Float }
            Expr::Str(_)   => { self.tick(true);  Ty::Str }
            Expr::Bool(_)  => { self.tick(true);  Ty::Bool }
            Expr::Nil      => { self.tick(true);  Ty::Nil }
            Expr::Ident(n) => {
                match self.env.get(n).cloned() {
                    Some(s) => { self.tick(true); self.instantiate(&s) }
                    None    => { self.tick(false); Ty::Any }
                }
            }
            Expr::List(v)  => {
                let tys: Vec<Ty> = v.iter().map(|x| self.check_expr(x)).collect();
                // Lists are homogeneous: every element must be mutually
                // compatible; a non-empty list of concrete element type
                // is typed (`[]` has an unknown element type).
                let homogeneous = tys.iter().all(|t| t.is_compatible(&tys[0]));
                if !homogeneous {
                    self.report.errors.push(format!(
                        "heterogeneous list literal: {:?} vs {:?}", tys[0], tys));
                }
                let typed = homogeneous && !tys.is_empty()
                    && tys.iter().all(|t| is_concrete(t));
                self.tick(typed);
                Ty::List(tys.first().cloned().map(Box::new))
            }
            Expr::Map(p)   => {
                for (k, v) in p { self.check_expr(k); self.check_expr(v); }
                self.tick(false);
                Ty::Map(None, None)
            }
            Expr::Range { start, end, .. } => {
                self.check_expr(start);
                self.check_expr(end);
                self.tick(false);
                Ty::Any
            }
            Expr::Unary { op, rhs } => {
                let t = self.check_expr(rhs);
                self.tick(is_concrete(&t));
                match op {
                    UnOp::Neg => t,
                    UnOp::Not => Ty::Bool,
                    UnOp::Deref => match t {
                        Ty::Ref { inner, .. } => *inner,
                        _ => Ty::Any,
                    },
                }
            }
            Expr::Deref { inner } => {
                let t = self.check_expr(inner);
                match t {
                    Ty::Ref { inner, .. } => *inner,
                    _ => Ty::Any,
                }
            }
            Expr::Binary { op, lhs, rhs } => {
                let a = self.check_expr(lhs);
                let b = self.check_expr(rhs);
                // A binary expression is statically typed when both
                // operands are (coverage/strict-mode semantics).
                self.tick(is_concrete(&a) && is_concrete(&b));
                // Validate operator/operand combinations against the
                // evaluator's supported set (see rept-runtime binop).
                // Non-concrete operands stay dynamic (inference may
                // still resolve them).
                let supported = |op: &BinOp, a: &Ty, b: &Ty| -> bool {
                    use BinOp::*;
                    match op {
                        Add => matches!((a, b),
                            (Ty::Int, Ty::Int) | (Ty::Float, Ty::Float)
                            | (Ty::Str, Ty::Str)),
                        Sub | Mul | Div => matches!((a, b),
                            (Ty::Int, Ty::Int) | (Ty::Float, Ty::Float)),
                        Lt | Gt | Le | Ge => matches!((a, b), (Ty::Int, Ty::Int)),
                        Eq | Ne | And | Or => true,
                    }
                };
                match op {
                    BinOp::Add | BinOp::Sub | BinOp::Mul | BinOp::Div
                    | BinOp::Lt | BinOp::Gt | BinOp::Le | BinOp::Ge => {
                        let dynamic = !is_concrete(&a) || !is_concrete(&b);
                        if dynamic || supported(op, &a, &b) {
                            if matches!(op, BinOp::Add | BinOp::Sub | BinOp::Mul | BinOp::Div) { a } else { Ty::Bool }
                        } else {
                            self.report.errors.push(format!(
                                "cannot apply {:?} to {:?} and {:?}", op, a, b));
                            Ty::Any
                        }
                    }
                    _ => Ty::Bool,
                }
            }
            Expr::Assign { target, value } => {
                self.check_expr(target);
                self.check_expr(value)
            }
            Expr::Call { callee, args, .. } => {
                if let Expr::Member { obj, name } = &**callee {
                    if matches!(&**obj, Expr::Ident(n) if n == "Tensor") {
                        self.tick(true);
                        let atys: Vec<Ty> = args.iter().map(|a| self.check_expr(a)).collect();
                        // element-wise ops keep the input shape
                        let elemwise_shape = |i: usize| atys.get(i)
                            .and_then(|t| match t {
                                Ty::Tensor { shape, .. } => Some(shape.clone()),
                                _ => None,
                            })
                            .unwrap_or_default();
                        return match name.as_str() {
                            "zeros" => Ty::Tensor {
                                elem: Box::new(Ty::Float),
                                shape: shape_from_args(args),
                            },
                            "add" => Ty::Tensor {
                                elem: Box::new(Ty::Float),
                                shape: elemwise_shape(0),
                            },
                            "relu" => Ty::Tensor {
                                elem: Box::new(Ty::Float),
                                shape: elemwise_shape(0),
                            },
                            // matmul's result shape is not statically known
                            "matmul" => Ty::Tensor {
                                elem: Box::new(Ty::Float),
                                shape: vec![],
                            },
                            _ => Ty::Any,
                        };
                    }
                    let recv_ty = self.check_expr(obj);
                    let arg_tys: Vec<Ty> = args.iter().map(|a| self.check_expr(a)).collect();
                    if let Ty::Struct { name: sname, .. } = &recv_ty {
                        if let Some(scheme) = self.methods.get(&(sname.clone(), name.clone())).cloned() {
                            let mt = self.instantiate(&scheme);
                            if let Ty::Fn { params, ret } = mt {
                                if params.len() != arg_tys.len() + 1 {
                                    self.report.errors.push(format!(
                                        "method {}.{}: expects {}, got {}",
                                        sname, name, params.len() - 1, arg_tys.len()));
                                }
                                return *ret;
                            }
                        } else {
                            self.report.errors.push(format!(
                                "struct {} has no method {}", sname, name));
                        }
                    }
                    return Ty::Any;
                }
                // `print` is variadic at runtime; any arity is valid.
                if let Expr::Ident(n) = &**callee {
                    if n == "print" {
                        self.tick(true);
                        for a in args { self.check_expr(a); }
                        return Ty::Nil;
                    }
                }
                let cty = self.check_expr(callee);
                let atys: Vec<Ty> = args.iter().map(|a| self.check_expr(a)).collect();
                let cty = self.infer.resolve(&cty);
                if let Ty::Fn { params, ret } = &cty {
                    if params.len() != args.len() {
                        self.report.errors.push(format!(
                            "arity mismatch: expects {}, got {}", params.len(), args.len()));
                    } else {
                        for (i, (p, a)) in params.iter().zip(atys.iter()).enumerate() {
                            if let Err(e) = self.infer.unify(p, a) {
                                self.report.errors.push(format!(
                                    "argument {}: {} (expected {:?}, got {:?})",
                                    i, e, p, a));
                            }
                        }
                    }
                    return (**ret).clone();
                }
                let params: Vec<Ty> = atys.iter().map(|_| self.infer.fresh()).collect();
                let ret = self.infer.fresh();
                let ft = Ty::Fn { params: params.clone(), ret: Box::new(ret.clone()) };
                let _ = self.infer.unify(&cty, &ft);
                for (p, a) in params.iter().zip(atys.iter()) {
                    let _ = self.infer.unify(p, a);
                }
                // The inferred return type; may still be an unresolved
                // metavariable, which callers treat as unknown.
                self.infer.resolve(&ret)
            }
            _ => Ty::Any,
        }
    }
}

/// A type is concrete when it is statically known: not the `Any`
/// fallback and not an unresolved inference metavariable.
fn is_concrete(t: &Ty) -> bool {
    !matches!(t, Ty::Any | Ty::Meta(_))
}

/// Substitute type metavariables throughout a (possibly composite) type,
/// mirroring `InferState::resolve` but with an explicit substitution map
/// (used when instantiating polymorphic schemes).
fn subst(t: &Ty, subs: &HashMap<u32, Ty>) -> Ty {
    match t {
        Ty::Meta(id) => subs.get(id).cloned().unwrap_or_else(|| t.clone()),
        Ty::List(e) => Ty::List(e.as_ref().map(|e| Box::new(subst(e, subs)))),
        Ty::Map(k, v) => Ty::Map(
            k.as_ref().map(|k| Box::new(subst(k, subs))),
            v.as_ref().map(|v| Box::new(subst(v, subs))),
        ),
        Ty::Ref { mutable, inner } => Ty::Ref { mutable: *mutable, inner: Box::new(subst(inner, subs)) },
        Ty::Shared { inner } => Ty::Shared { inner: Box::new(subst(inner, subs)) },
        Ty::Fn { params, ret } => Ty::Fn {
            params: params.iter().map(|p| subst(p, subs)).collect(),
            ret: Box::new(subst(ret, subs)),
        },
        Ty::Struct { name, generics } => Ty::Struct {
            name: name.clone(),
            generics: generics.iter().map(|g| subst(g, subs)).collect(),
        },
        Ty::Tensor { elem, shape } => Ty::Tensor { elem: Box::new(subst(elem, subs)), shape: shape.clone() },
        _ => t.clone(),
    }
}

fn shape_from_args(args: &[Expr]) -> Vec<usize> {
    args.iter().filter_map(|a| match a {
        Expr::Int(n) if *n >= 0 => Some(*n as usize),
        _ => None,
    }).collect()
}
