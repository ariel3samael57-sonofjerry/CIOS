use std::sync::mpsc::{channel, Receiver, Sender};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex};

use rept_arena::arena::Arena;
use rept_tensor::tensor::Tensor;

use crate::agent::{spawn_agent, Message};
use crate::env::Env;
use crate::value::{
    AgentHandle, Closure, MemoryKind, RefHandle, RemoteHandle, StructValue, Value,
};
use rept_ast::nodes::{BinOp, Expr, Stmt, UnOp};
use rept_manual::allocate::ManualHeap;

pub static NEXT_AGENT_ID: AtomicU64 = AtomicU64::new(1);

thread_local! {
    static INBOX:    Mutex<Option<Receiver<Value>>> = Mutex::new(None);
    static REPLY_TX: Mutex<Option<Sender<Value>>>  = Mutex::new(None);
    static METHOD_TABLE: std::cell::RefCell<std::collections::HashMap<String, Value>> =
        std::cell::RefCell::new(std::collections::HashMap::new());
    static MANUAL_HEAP: ManualHeap = ManualHeap::new();
    static CURRENT_ARENA: std::cell::RefCell<Option<Arc<Arena>>> = std::cell::RefCell::new(None);
}

pub fn register_method(key: String, v: Value) {
    METHOD_TABLE.with(|c| c.borrow_mut().insert(key, v));
}

pub mod registry_bridge {
    use std::cell::RefCell;
    use crate::registry::{AgentSpec, Registry};

    thread_local! {
        static CURRENT: RefCell<Option<Registry>> = RefCell::new(None);
    }

    pub fn set(r: Registry) { CURRENT.with(|c| *c.borrow_mut() = Some(r)); }
    pub fn lookup(name: &str) -> Option<AgentSpec> {
        CURRENT.with(|c| c.borrow().as_ref().and_then(|r| r.get(name)))
    }
}

pub struct Evaluator;

impl Evaluator {
    pub fn eval_block(stmts: &[Stmt], env: &mut Env) -> Result<Value, String> {
        let mut last = Value::Nil;
        for s in stmts { last = Self::eval_stmt(s, env)?; }
        Ok(last)
    }

    pub fn eval_stmt(stmt: &Stmt, env: &mut Env) -> Result<Value, String> {
        match stmt {
            Stmt::Let { name, value, .. } => {
                let v = Self::eval_expr(value, env)?;
                env.define(name.clone(), v);
                Ok(Value::Nil)
            }
            Stmt::Fn { name, self_ty, generics, params, ret, body } => {
                let closure = Value::Closure(Closure {
                    name: Some(name.clone()),
                    params: params.iter().map(|(n, _)| n.clone()).collect(),
                    ret: ret.clone(),
                    body: body.clone(),
                    env: env.clone(),
                    method_self_ty: self_ty.clone(),
                    generics: generics.clone(),
                });
                let key = match self_ty {
                    Some(t) => format!("{}::{}", t, name),
                    None    => name.clone(),
                };
                env.define(key.clone(), closure.clone());
                register_method(key, closure);
                Ok(Value::Nil)
            }
            Stmt::Agent { .. }  => Ok(Value::Nil),
            Stmt::Struct { .. } => Ok(Value::Nil),
            Stmt::If { cond, then, els } => {
                if Self::eval_expr(cond, env)?.truthy() {
                    Self::eval_block(then, env)
                } else if let Some(e) = els {
                    Self::eval_block(e, env)
                } else { Ok(Value::Nil) }
            }
            Stmt::While { cond, body } => {
                while Self::eval_expr(cond, env)?.truthy() {
                    Self::eval_block(body, env)?;
                }
                Ok(Value::Nil)
            }
            Stmt::For { var, iter, body } => {
                let v = Self::eval_expr(iter, env)?;
                let items: Vec<Value> = match v {
                    Value::Range { start, end, inclusive } => {
                        let hi = if inclusive { end + 1 } else { end };
                        (start..hi).map(Value::Int).collect()
                    }
                    Value::List(v) => v,
                    _ => return Err("for-loop expects range or list".into()),
                };
                for item in items {
                    env.define(var.clone(), item);
                    Self::eval_block(body, env)?;
                }
                Ok(Value::Nil)
            }
            Stmt::Return(e) => match e {
                Some(e) => Self::eval_expr(e, env),
                None    => Ok(Value::Nil),
            },
            Stmt::Expr(e) => Self::eval_expr(e, env),
        }
    }

    pub fn eval_expr(expr: &Expr, env: &mut Env) -> Result<Value, String> {
        match expr {
            Expr::Int(i)   => Ok(Value::Int(*i)),
            Expr::Float(x) => Ok(Value::Float(*x)),
            Expr::Str(s)   => Ok(Value::Str(s.clone())),
            Expr::Bool(b)  => Ok(Value::Bool(*b)),
            Expr::Nil      => Ok(Value::Nil),
            Expr::Ident(n) => {
                if n == "arena" {
                    let a = CURRENT_ARENA.with(|c| c.borrow().clone());
                    match a {
                        Some(a) => return Ok(Value::Native(format!("<arena:{:p}>", Arc::as_ptr(&a)))),
                        None => return Ok(Value::Native("<arena:unbound>".into())),
                    }
                }
                env.lookup(n).ok_or_else(|| format!("undefined: {}", n))
            }
            Expr::List(v)  => v.iter().map(|e| Self::eval_expr(e, env)).collect::<Result<_,_>>().map(Value::List),
            Expr::Map(p)   => {
                let mut m = std::collections::BTreeMap::new();
                for (k, v) in p {
                    let kk = match Self::eval_expr(k, env)? {
                        Value::Str(s) => s,
                        other => format!("{:?}", other),
                    };
                    m.insert(kk, Self::eval_expr(v, env)?);
                }
                Ok(Value::Map(m))
            }
            Expr::Range { start, end, inclusive } => {
                let s = match Self::eval_expr(start, env)? {
                    Value::Int(i) => i,
                    _ => return Err("range start must be Int".into()),
                };
                let e = match Self::eval_expr(end, env)? {
                    Value::Int(i) => i,
                    _ => return Err("range end must be Int".into()),
                };
                Ok(Value::Range { start: s, end: e, inclusive: *inclusive })
            }
            Expr::Unary { op, rhs } => {
                let v = Self::eval_expr(rhs, env)?;
                match (op, v) {
                    (UnOp::Neg, Value::Int(i))   => Ok(Value::Int(-i)),
                    (UnOp::Neg, Value::Float(f)) => Ok(Value::Float(-f)),
                    (UnOp::Not, v)               => Ok(Value::Bool(!v.truthy())),
                    (UnOp::Deref, v)             => Self::deref(v),
                    _ => Err("bad unary operand".into()),
                }
            }
            Expr::Deref { inner } => {
                let v = Self::eval_expr(inner, env)?;
                Self::deref(v)
            }
            Expr::Binary { op, lhs, rhs } => {
                let a = Self::eval_expr(lhs, env)?;
                let b = Self::eval_expr(rhs, env)?;
                Self::binop(*op, a, b)
            }
            Expr::Assign { target, value } => {
                let v = Self::eval_expr(value, env)?;
                if let Expr::Ident(name) = &**target {
                    env.assign(name, v.clone())?;
                    return Ok(v);
                }
                if let Expr::Member { obj, name } = &**target {
                    if let Expr::Ident(root) = &**obj {
                        return Self::write_field(env, root, name, v);
                    }
                }
                if let Expr::Deref { inner } = &**target {
                    return Self::deref_assign(env, inner, v);
                }
                Err("assign target must be identifier, field, or *ref".into())
            }
            Expr::Call { callee, args, .. } => {
                if let Expr::Member { obj, name } = &**callee {
                    if matches!(&**obj, Expr::Ident(n) if n == "Tensor") {
                        return Self::tensor_call(name, args, env);
                    }
                    if matches!(&**obj, Expr::Ident(n) if n == "arena") {
                        return Self::arena_call(name, args, env);
                    }
                    // Method call on a struct receiver (`p.sum()`): dispatch
                    // via the method table (`fn Point::sum(self)`) when a
                    // method exists; otherwise read the field and call it
                    // (function-valued struct fields).
                    let recv = Self::eval_expr(obj, env)?;
                    let argv: Vec<Value> = args.iter()
                        .map(|a| Self::eval_expr(a, env))
                        .collect::<Result<_,_>>()?;
                    if let Value::Struct(ref st) = recv {
                        let key = format!("{}::{}", st.name, name);
                        let has_method = METHOD_TABLE.with(|c| c.borrow().contains_key(&key));
                        if has_method {
                            return Self::call_method(recv, name.as_str(), argv);
                        }
                    }
                    let callee_val = Self::read_field(recv, name)?;
                    return Self::call(callee_val, argv);
                }
                if let Expr::Ident(n) = &**callee {
                    if n == "receive" {
                        return INBOX.with(|c| {
                            let guard = c.lock().unwrap();
                            match guard.as_ref() {
                                Some(rx) => rx.recv().map_err(|e| e.to_string()),
                                None     => Err("receive() outside reply context".into()),
                            }
                        });
                    }
                    if n == "self" {
                        return Ok(Value::Native("<reply>".into()));
                    }
                    if n == "print" {
                        for a in args { println!("{:?}", Self::eval_expr(a, env)?); }
                        return Ok(Value::Nil);
                    }
                    if n == "length" {
                        if args.len() != 1 { return Err("length expects 1 arg".into()); }
                        let v = Self::eval_expr(&args[0], env)?;
                        return Ok(Value::Int(match v {
                            Value::List(v) => v.len() as i64,
                            Value::Str(s)  => s.chars().count() as i64,
                            _ => return Err("length expects List or Str".into()),
                        }));
                    }
                    if n == "str_concat" {
                        if args.len() != 2 { return Err("str_concat expects 2 args".into()); }
                        let a = Self::eval_expr(&args[0], env)?;
                        let b = Self::eval_expr(&args[1], env)?;
                        match (a, b) {
                            (Value::Str(a), Value::Str(b)) => {
                                return Ok(Value::Str(format!("{}{}", a, b)));
                            }
                            _ => return Err("str_concat expects Str arguments".into()),
                        }
                    }
                    if n == "int_to_str" {
                        if args.len() != 1 { return Err("int_to_str expects 1 arg".into()); }
                        let v = Self::eval_expr(&args[0], env)?;
                        match v {
                            Value::Int(i) => return Ok(Value::Str(i.to_string())),
                            _ => return Err("int_to_str expects an Int".into()),
                        }
                    }
                    if n == "alloc" {
                        if args.len() != 1 { return Err("alloc expects 1 arg".into()); }
                        let v = Self::eval_expr(&args[0], env)?;
                        let size = match v {
                            Value::Int(i) if i >= 0 => i as usize,
                            _ => return Err("alloc expects a non-negative Int".into()),
                        };
                        let ptr = MANUAL_HEAP.with(|h| h.alloc(size));
                        return Ok(Value::ManualPtr(ptr));
                    }
                    if n == "free" {
                        if args.len() != 1 { return Err("free expects 1 arg".into()); }
                        let v = Self::eval_expr(&args[0], env)?;
                        let ptr = match v {
                            Value::ManualPtr(p) => p,
                            _ => return Err("free expects a ManualPtr".into()),
                        };
                        MANUAL_HEAP.with(|h| h.free(ptr))?;
                        return Ok(Value::Nil);
                    }
                    if let Some(v) = Self::try_bare_metal(n, args, env)? {
                        return Ok(v);
                    }
                }
                let callee = Self::eval_expr(callee, env)?;
                let argv: Vec<Value> = args.iter()
                    .map(|a| Self::eval_expr(a, env))
                    .collect::<Result<_,_>>()?;
                Self::call(callee, argv)
            }
            Expr::Member { obj, name } => {
                let o = Self::eval_expr(obj, env)?;
                Self::read_field(o, name)
            }
            Expr::Index { obj, idx } => {
                let o = Self::eval_expr(obj, env)?;
                let i = Self::eval_expr(idx, env)?;
                match (o, i) {
                    (Value::List(v), Value::Int(i)) => v.get(i as usize).cloned().ok_or("index out of range".into()),
                    _ => Err("bad index".into()),
                }
            }
            Expr::Send { target, msg } => {
                let t = Self::eval_expr(target, env)?;
                let (name, argv, wants_reply) = Self::parse_message(msg, env)?;
                match t {
                    Value::Agent(AgentHandle { tx, .. }) => {
                        let reply = if wants_reply {
                            let (rtx, rrx) = channel::<Value>();
                            REPLY_TX.with(|c| *c.lock().unwrap() = Some(rtx.clone()));
                            INBOX.with(|c| *c.lock().unwrap() = Some(rrx));
                            Some(rtx)
                        } else { None };
                        tx.lock().unwrap()
                            .send(Message::Invoke { message: name, args: argv, reply })
                            .map_err(|e| e.to_string())?;
                    }
                    Value::Remote(RemoteHandle { id, client, .. }) => {
                        let rrx = client.invoke(id, &name, argv, wants_reply);
                        if wants_reply {
                            INBOX.with(|c| *c.lock().unwrap() = Some(rrx));
                        }
                    }
                    other => return Err(format!("send target must be agent, got {:?}", other)),
                }
                Ok(Value::Nil)
            }
            Expr::Spawn { agent } => {
                let spec = registry_bridge::lookup(agent)
                    .ok_or_else(|| format!("unknown agent: {}", agent))?;
                let id = NEXT_AGENT_ID.fetch_add(1, Ordering::SeqCst);
                let h = spawn_agent(id, spec, env.snapshot());
                Ok(Value::Agent(h))
            }
            Expr::SpawnOn { addr, agent } => {
                let addr_val = Self::eval_expr(addr, env)?;
                let addr_str = match addr_val {
                    Value::Str(s) => s,
                    other => return Err(format!("spawn_on: addr must be Str, got {:?}", other)),
                };
                let client = crate::remote::client()
                    .ok_or_else(|| "spawn_on: no remote client installed (run with --connect)".to_string())?;
                let source = match env.lookup("__source__") {
                    Some(Value::Str(s)) => s,
                    _ => return Err("spawn_on: __source__ not set".into()),
                };
                let id = client.spawn(agent, &source).map_err(|e| e.to_string())?;
                let _ = (addr_str, source);
                Ok(Value::Remote(RemoteHandle {
                    id,
                    name: agent.clone(),
                    client,
                }))
            }
            Expr::FnLit { generics, params, body, ret } => Ok(Value::Closure(Closure {
                name: None,
                params: params.iter().map(|(n, _)| n.clone()).collect(),
                ret: ret.clone(),
                body: body.clone(),
                env: env.clone(),
                method_self_ty: None,
                generics: generics.clone(),
            })),
            Expr::Borrow { mutable, inner } => {
                let v = Self::eval_expr(inner, env)?;
                if *mutable {
                    Ok(Value::Ref(RefHandle::Mut(Arc::new(Mutex::new(v)))))
                } else {
                    Ok(Value::Borrowed(Box::new(v)))
                }
            }
            Expr::Move { inner } => {
                if let Expr::Ident(name) = &**inner {
                    let v = env.lookup(name).ok_or_else(|| format!("undefined: {}", name))?;
                    if v.is_moved() { return Err(format!("use of moved value: {}", name)); }
                    env.assign(name, Value::Moved)?;
                    Ok(v)
                } else if let Expr::Member { obj, name } = &**inner {
                    if let Expr::Ident(root) = &**obj {
                        return Self::move_field(env, root, name);
                    }
                    Err("move target must be Ident or Ident.field".into())
                } else {
                    Self::eval_expr(inner, env)
                }
            }
            Expr::SharedOf { inner } => {
                let v = Self::eval_expr(inner, env)?;
                Ok(Value::Shared(Arc::new(v)))
            }
            Expr::StructLit { name, fields, .. } => {
                let mut fm = std::collections::BTreeMap::new();
                for (k, v) in fields {
                    fm.insert(k.clone(), Self::eval_expr(v, env)?);
                }
                Ok(Value::Struct(StructValue { name: name.clone(), fields: fm }))
            }
            Expr::ManualBlock { body } => Self::eval_block(body, env),
            Expr::ArenaBlock { body } => {
                let arena = Arc::new(Arena::new());
                arena.reserve(64 * 1024);
                let prev = CURRENT_ARENA.with(|c| {
                    let prev = c.borrow().clone();
                    *c.borrow_mut() = Some(arena.clone());
                    prev
                });
                let res = Self::eval_block(body, env);
                arena.reset();
                CURRENT_ARENA.with(|c| *c.borrow_mut() = prev);
                res
            }
        }
    }

    fn tensor_call(name: &str, args: &[Expr], env: &mut Env) -> Result<Value, String> {
        match name {
            "zeros" => {
                if args.len() != 2 { return Err("Tensor::zeros expects (rows, cols)".into()); }
                let rows = match Self::eval_expr(&args[0], env)? {
                    Value::Int(i) if i >= 0 => i as usize,
                    _ => return Err("Tensor::zeros: rows must be non-negative Int".into()),
                };
                let cols = match Self::eval_expr(&args[1], env)? {
                    Value::Int(i) if i >= 0 => i as usize,
                    _ => return Err("Tensor::zeros: cols must be non-negative Int".into()),
                };
                Ok(Value::TensorValue(Arc::new(Tensor::zeros(rows, cols))))
            }
            "add" | "matmul" => {
                if args.len() != 2 { return Err(format!("Tensor::{} expects 2 args", name)); }
                let a = match Self::eval_expr(&args[0], env)? {
                    Value::TensorValue(t) => t,
                    _ => return Err(format!("Tensor::{}: arg 0 must be Tensor", name)),
                };
                let b = match Self::eval_expr(&args[1], env)? {
                    Value::TensorValue(t) => t,
                    _ => return Err(format!("Tensor::{}: arg 1 must be Tensor", name)),
                };
                let r = if name == "add" { a.add(&b)? } else { a.matmul(&b)? };
                Ok(Value::TensorValue(Arc::new(r)))
            }
            "relu" => {
                if args.len() != 1 { return Err("Tensor::relu expects 1 arg".into()); }
                let a = match Self::eval_expr(&args[0], env)? {
                    Value::TensorValue(t) => t,
                    _ => return Err("Tensor::relu: arg must be Tensor".into()),
                };
                Ok(Value::TensorValue(Arc::new(a.relu())))
            }
            _ => Err(format!("unknown Tensor constructor: {}", name)),
        }
    }

    fn arena_call(name: &str, args: &[Expr], env: &mut Env) -> Result<Value, String> {
        let arena = CURRENT_ARENA.with(|c| c.borrow().clone())
            .ok_or_else(|| format!("arena.{} outside `arena {{ ... }}`", name))?;
        match name {
            "alloc" => {
                if args.len() != 1 { return Err("arena.alloc expects 1 arg".into()); }
                let n = match Self::eval_expr(&args[0], env)? {
                    Value::Int(i) if i >= 0 => i as usize,
                    _ => return Err("arena.alloc expects a non-negative Int".into()),
                };
                let p = arena.alloc(n).ok_or("arena out of memory")?;
                Ok(Value::ArenaPtr(p))
            }
            "reset" => {
                arena.reset();
                Ok(Value::Nil)
            }
            _ => Err(format!("unknown arena method: {}", name)),
        }
    }

    fn try_bare_metal(name: &str, args: &[Expr], env: &mut Env) -> Result<Option<Value>, String> {
        match name {
            "port_in" => {
                if args.len() != 1 { return Err("port_in expects 1 arg".into()); }
                let _port = Self::eval_expr(&args[0], env)?;
                Ok(Some(Value::Int(0)))
            }
            "port_out" => {
                if args.len() != 2 { return Err("port_out expects 2 args".into()); }
                let _p = Self::eval_expr(&args[0], env)?;
                let _v = Self::eval_expr(&args[1], env)?;
                Ok(Some(Value::Nil))
            }
            "volatile_read" => {
                if args.len() != 1 { return Err("volatile_read expects 1 arg".into()); }
                let _addr = Self::eval_expr(&args[0], env)?;
                Ok(Some(Value::Int(0)))
            }
            "volatile_write" => {
                if args.len() != 2 { return Err("volatile_write expects 2 args".into()); }
                let _a = Self::eval_expr(&args[0], env)?;
                let _v = Self::eval_expr(&args[1], env)?;
                Ok(Some(Value::Nil))
            }
            "hlt" => Ok(Some(Value::Nil)),
            "cli" => Ok(Some(Value::Nil)),
            "sti" => Ok(Some(Value::Nil)),
            "rdmsr" => {
                if args.len() != 1 { return Err("rdmsr expects 1 arg".into()); }
                let _r = Self::eval_expr(&args[0], env)?;
                Ok(Some(Value::Int(0)))
            }
            "wrmsr" => {
                if args.len() != 2 { return Err("wrmsr expects 2 args".into()); }
                let _r = Self::eval_expr(&args[0], env)?;
                let _v = Self::eval_expr(&args[1], env)?;
                Ok(Some(Value::Nil))
            }
            "cpuid" => {
                if args.len() != 1 { return Err("cpuid expects 1 arg".into()); }
                let _leaf = Self::eval_expr(&args[0], env)?;
                Ok(Some(Value::List(vec![
                    Value::Int(0), Value::Int(0), Value::Int(0), Value::Int(0),
                ])))
            }
            _ => Ok(None),
        }
    }

    fn deref(v: Value) -> Result<Value, String> {
        match v {
            Value::Borrowed(b) => Ok(*b),
            Value::Ref(RefHandle::Shared(a)) => Ok((*a).clone()),
            Value::Ref(RefHandle::Mut(m))    => Ok(m.lock().unwrap().clone()),
            other => Err(format!("cannot deref: {:?}", other)),
        }
    }

    fn deref_assign(env: &mut Env, target: &Expr, value: Value) -> Result<Value, String> {
        if let Expr::Ident(name) = target {
            let cur = env.lookup(name).ok_or_else(|| format!("undefined: {}", name))?;
            match cur {
                Value::Ref(RefHandle::Mut(m)) => {
                    *m.lock().unwrap() = value.clone();
                    return Ok(value);
                }
                _ => return Err("deref-assign requires &mut".into()),
            }
        }
        Err("deref-assign target must be an identifier".into())
    }

    fn read_field(o: Value, name: &str) -> Result<Value, String> {
        let o = match o {
            Value::Ref(RefHandle::Shared(v)) => (*v).clone(),
            Value::Ref(RefHandle::Mut(m))    => m.lock().unwrap().clone(),
            Value::Shared(a)                 => (*a).clone(),
            other                            => other,
        };
        if let Value::MemoryMap(mm) = &o {
            match name {
                "entries" => {
                    let mut out = Vec::new();
                    for r in &mm.entries {
                        let mut fields = std::collections::BTreeMap::new();
                        fields.insert("base".into(),   Value::Int(r.base as i64));
                        fields.insert("length".into(), Value::Int(r.length as i64));
                        fields.insert("kind".into(),   Value::Int(match r.kind {
                            MemoryKind::Usable       => 1,
                            MemoryKind::Reserved     => 2,
                            MemoryKind::AcpiReclaim  => 3,
                            MemoryKind::AcpiNvs      => 4,
                            MemoryKind::BadMemory    => 5,
                        }));
                        out.push(Value::Struct(StructValue {
                            name: "MemoryRegion".into(),
                            fields,
                        }));
                    }
                    return Ok(Value::List(out));
                }
                "usable_bytes" => {
                    let sum: u64 = mm.entries.iter()
                        .filter(|r| r.kind == MemoryKind::Usable)
                        .map(|r| r.length)
                        .sum();
                    return Ok(Value::Int(sum as i64));
                }
                "total_bytes" => {
                    let sum: u64 = mm.entries.iter().map(|r| r.length).sum();
                    return Ok(Value::Int(sum as i64));
                }
                _ => return Err(format!("MemoryMap has no field {}", name)),
            }
        }
        match o {
            Value::Struct(s) => s.fields.get(name).cloned().ok_or_else(|| format!("no field {}", name)),
            other => Err(format!("field access on non-struct: {:?}", other)),
        }
    }

    fn write_field(env: &mut Env, root: &str, name: &str, value: Value) -> Result<Value, String> {
        let mut cur = env.lookup(root).ok_or_else(|| format!("undefined: {}", root))?;
        match &mut cur {
            Value::Struct(s) => {
                if !s.fields.contains_key(name) {
                    return Err(format!("struct {} has no field {}", s.name, name));
                }
                s.fields.insert(name.into(), value.clone());
            }
            other => return Err(format!("field write on non-struct: {:?}", other)),
        }
        env.assign(root, cur)?;
        Ok(value)
    }

    fn move_field(env: &mut Env, root: &str, name: &str) -> Result<Value, String> {
        let mut cur = env.lookup(root).ok_or_else(|| format!("undefined: {}", root))?;
        let v = match &mut cur {
            Value::Struct(s) => {
                let v = s.fields.get(name).cloned().ok_or_else(|| format!("no field {}", name))?;
                if v.is_moved() { return Err(format!("use of moved field: {}.{}", root, name)); }
                s.fields.insert(name.into(), Value::Moved);
                v
            }
            other => return Err(format!("field move on non-struct: {:?}", other)),
        };
        env.assign(root, cur)?;
        Ok(v)
    }

    fn parse_message(expr: &Expr, env: &mut Env) -> Result<(String, Vec<Value>, bool), String> {
        match expr {
            Expr::Call { callee, args, .. } => {
                let name = match &**callee {
                    Expr::Ident(n) => n.clone(),
                    _ => return Err("message must be Identifier(...)".into()),
                };
                let mut vals = Vec::new();
                let mut wants_reply = false;
                for a in args {
                    if let Expr::Call { callee, args: empty, .. } = a {
                        if matches!(&**callee, Expr::Ident(n) if n == "self") && empty.is_empty() {
                            wants_reply = true;
                            vals.push(Value::Native("<reply>".into()));
                            continue;
                        }
                    }
                    vals.push(Self::eval_expr(a, env)?);
                }
                Ok((name, vals, wants_reply))
            }
            _ => Err("message must be Identifier(...)".into()),
        }
    }

    fn call_method(recv: Value, name: &str, argv: Vec<Value>) -> Result<Value, String> {
        // The reply handle's `send` — dispatch by receiver kind, not
        // method name alone, so struct methods named `send` work.
        if name == "send" && matches!(recv, Value::Native(ref n) if n == "<reply>") {
            if argv.len() != 1 { return Err("reply.send expects 1 arg".into()); }
            let v = argv.into_iter().next().unwrap();
            return REPLY_TX.with(|c| {
                let guard = c.lock().unwrap();
                if let Some(tx) = guard.as_ref() {
                    tx.send(v).map_err(|e| e.to_string())?;
                }
                Ok(Value::Nil)
            });
        }
        let type_name = match &recv {
            Value::Struct(s) => s.name.clone(),
            _ => return Err(format!("method {} on non-struct", name)),
        };
        let key = format!("{}::{}", type_name, name);
        let cl = METHOD_TABLE.with(|c| c.borrow().get(&key).cloned());
        let Some(Value::Closure(cl)) = cl else {
            return Err(format!("unknown method {}", key));
        };
        if cl.params.len() != argv.len() + 1 {
            return Err(format!(
                "method {} arity: expects {}, got {}",
                key, cl.params.len() - 1, argv.len()));
        }
        let mut scope = cl.env.child();
        scope.define(cl.params[0].clone(), recv);
        for (p, v) in cl.params.iter().skip(1).zip(argv.into_iter()) {
            scope.define(p.clone(), v);
        }
        Self::eval_block(&cl.body, &mut scope)
    }

    /// Call a function value. Public so the CLI can invoke `fn main`.
    pub fn call(callee: Value, args: Vec<Value>) -> Result<Value, String> {
        match callee {
            Value::Closure(cl) => {
                if cl.params.len() != args.len() {
                    return Err(format!(
                        "arity mismatch: {} expects {} args, got {}",
                        cl.name.as_deref().unwrap_or("<anon>"),
                        cl.params.len(), args.len()));
                }
                let mut scope = cl.env.child();
                for (p, v) in cl.params.iter().zip(args.into_iter()) {
                    scope.define(p.clone(), v);
                }
                Self::eval_block(&cl.body, &mut scope)
            }
            Value::Native(n) if n == "<reply>" => Ok(Value::Native("<reply>".into())),
            other => Err(format!("not callable: {:?}", other)),
        }
    }

    fn binop(op: BinOp, a: Value, b: Value) -> Result<Value, String> {
        use BinOp::*;
        Ok(match (op, a, b) {
            (Add, Value::Int(x), Value::Int(y)) => Value::Int(x + y),
            (Add, Value::Float(x), Value::Float(y)) => Value::Float(x + y),
            (Add, Value::Str(x), Value::Str(y)) => Value::Str(x + &y),
            (Sub, Value::Int(x), Value::Int(y)) => Value::Int(x - y),
            (Sub, Value::Float(x), Value::Float(y)) => Value::Float(x - y),
            (Mul, Value::Int(x), Value::Int(y)) => Value::Int(x * y),
            (Mul, Value::Float(x), Value::Float(y)) => Value::Float(x * y),
            (Div, Value::Int(x), Value::Int(y)) => Value::Int(x / y),
            (Div, Value::Float(x), Value::Float(y)) => Value::Float(x / y),
            (Eq, x, y) => Value::Bool(format!("{:?}", x) == format!("{:?}", y)),
            (Ne, x, y) => Value::Bool(format!("{:?}", x) != format!("{:?}", y)),
            (Lt, Value::Int(x), Value::Int(y)) => Value::Bool(x < y),
            (Gt, Value::Int(x), Value::Int(y)) => Value::Bool(x > y),
            (Le, Value::Int(x), Value::Int(y)) => Value::Bool(x <= y),
            (Ge, Value::Int(x), Value::Int(y)) => Value::Bool(x >= y),
            (And, x, y) => Value::Bool(x.truthy() && y.truthy()),
            (Or, x, y) => Value::Bool(x.truthy() || y.truthy()),
            (op, x, y) => return Err(format!("bad operands {:?} {:?} {:?}", op, x, y)),
        })
    }
}