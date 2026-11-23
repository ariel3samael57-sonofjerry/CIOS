//! General Cranelift codegen for the v0.8 subset.

use std::collections::HashMap;

use cranelift::prelude::*;
use cranelift_codegen::ir::UserFuncName;
use cranelift_frontend::{FunctionBuilder, FunctionBuilderContext};
use cranelift_jit::{JITBuilder, JITModule};
use cranelift_module::{default_libcall_names, DataDescription, DataId, FuncId, Linkage, Module};
use cranelift_object::{ObjectBuilder, ObjectModule};

use rept_ast::nodes::{BinOp, Expr, Stmt, TypeAnn, UnOp};
use crate::layout::{LayoutTable, LayoutTy, ScalarTy};
use crate::lower::{is_native_eligible, ty_to_scalar};

pub enum Backend {
    Jit(JITModule),
    Object(ObjectModule),
}

#[derive(Clone)]
pub(crate) struct FnInfo {
    pub(crate) id:      FuncId,
    pub(crate) params:  Vec<LayoutTy>,
    pub(crate) ret:     LayoutTy,
    #[allow(dead_code)] // ABI bookkeeping; consumed by later passes
    pub(crate) has_sig: bool,
}

pub struct CompiledProgram {
    pub entry_name: String,
    pub entry_ret:  LayoutTy,
}

pub struct Compiler {
    pub(crate) backend: Backend,
    pub(crate) funcs:   HashMap<String, FnInfo>,
    layouts:   LayoutTable,
    /// Freestanding (--os) mode: `print` routes to the serial console,
    /// bare-metal builtins (`hlt`, ...) are available, and `MemoryMap`
    /// member access lowers to the `rept_mmap_*` helpers.
    freestanding: bool,
    /// Interned string literals -> emitted data objects.
    str_data: HashMap<String, DataId>,
    str_counter: usize,
}

fn block_filled(fb: &FunctionBuilder, block: Block) -> bool {
    match fb.func.layout.last_inst(block) {
        Some(inst) => fb.func.dfg.insts[inst].opcode().is_terminator(),
        None => false,
    }
}

impl Compiler {
    pub fn new_jit() -> Result<Self, String> {
        let mut flags = settings::builder();
        flags.set("use_colocated_libcalls", "false").map_err(|e| e.to_string())?;
        flags.set("is_pic", "false").map_err(|e| e.to_string())?;
        let isa_builder = cranelift_native::builder().map_err(|e| e.to_string())?;
        let isa = isa_builder.finish(settings::Flags::new(flags)).map_err(|e| e.to_string())?;
        let module = JITModule::new(JITBuilder::with_isa(isa, default_libcall_names()));
        Ok(Self {
            backend: Backend::Jit(module),
            funcs: HashMap::new(),
            layouts: LayoutTable::default(),
            freestanding: false,
            str_data: HashMap::new(),
            str_counter: 0,
        })
    }

    pub fn new_object() -> Result<Self, String> {
        let mut flags = settings::builder();
        flags.set("is_pic", "true").map_err(|e| e.to_string())?;
        let isa_builder = cranelift_native::builder().map_err(|e| e.to_string())?;
        let isa = isa_builder.finish(settings::Flags::new(flags)).map_err(|e| e.to_string())?;
        let obj = ObjectBuilder::new(isa, "rept_module", default_libcall_names())
            .map_err(|e| e.to_string())?;
        Ok(Self {
            backend: Backend::Object(ObjectModule::new(obj)),
            funcs: HashMap::new(),
            layouts: LayoutTable::default(),
            freestanding: false,
            str_data: HashMap::new(),
            str_counter: 0,
        })
    }

    /// Object backend for freestanding kernels: non-PIC (the kernel is
    /// linked at a fixed address by the linker script) with serial
    /// printing and bare-metal builtins enabled.
    pub fn new_freestanding() -> Result<Self, String> {
        let mut flags = settings::builder();
        flags.set("is_pic", "false").map_err(|e| e.to_string())?;
        let isa_builder = cranelift_native::builder().map_err(|e| e.to_string())?;
        let isa = isa_builder.finish(settings::Flags::new(flags)).map_err(|e| e.to_string())?;
        let obj = ObjectBuilder::new(isa, "rept_kernel", default_libcall_names())
            .map_err(|e| e.to_string())?;
        Ok(Self {
            backend: Backend::Object(ObjectModule::new(obj)),
            funcs: HashMap::new(),
            layouts: LayoutTable::default(),
            freestanding: true,
            str_data: HashMap::new(),
            str_counter: 0,
        })
    }

    fn module(&mut self) -> &mut dyn Module {
        match &mut self.backend {
            Backend::Jit(m)    => m,
            Backend::Object(m) => m,
        }
    }

    fn abi_of(l: LayoutTy, m: &mut dyn Module) -> (AbiParam, Type) {
        // ABI: structs are lowered by field at call sites. In practice
        // v0.8 only uses this for scalar/Str returns from native code;
        // struct-by-value is compiled as pointer-passed-struct-lowered
        // and is handled in lower_expr. The ABI here is the *declared*
        // ABI type used for function signatures.
        match l {
            LayoutTy::Scalar(ScalarTy::Int)   => (AbiParam::new(types::I64), types::I64),
            LayoutTy::Scalar(ScalarTy::Float) => (AbiParam::new(types::F64), types::F64),
            LayoutTy::Scalar(ScalarTy::Bool)  => (AbiParam::new(types::I8),  types::I8),
            LayoutTy::Str                     => {
                // Str is passed as two params: pointer + len.
                let _ = m;
                (AbiParam::new(types::I64), types::I64)
            }
            LayoutTy::Struct(_) => (AbiParam::new(types::I64), types::I64), // pointer
            LayoutTy::Ptr       => (AbiParam::new(types::I64), types::I64),
            LayoutTy::Unit      => (AbiParam::new(types::I64), types::I64),
        }
    }

    pub fn finalize(self) -> Result<Vec<u8>, String> {
        match self.backend {
            Backend::Object(m) => m.finish().emit().map_err(|e| e.to_string()),
            Backend::Jit(_) => Err("finalize: not an object backend".into()),
        }
    }

    pub fn compile_program(&mut self, stmts: &[Stmt]) -> Result<CompiledProgram, String> {
        self.compile_program_inner(stmts, None)
    }

    /// Like `compile_program`, but the entry function must be `entry`
    /// (used by the freestanding backend for `kernel_main`).
    pub fn compile_program_as(&mut self, stmts: &[Stmt], entry: &str) -> Result<CompiledProgram, String> {
        self.compile_program_inner(stmts, Some(entry))
    }

    fn compile_program_inner(&mut self, stmts: &[Stmt], entry_pref: Option<&str>) -> Result<CompiledProgram, String> {
        self.layouts = LayoutTable::build(stmts)?;

        // Pass 1: declare. The required entry (explicit, else `main`)
        // must be native-eligible; other ineligible functions are
        // skipped (callers get "unknown fn" if they reference one).
        let required = entry_pref.unwrap_or("main");
        let mut to_compile: Vec<&Stmt> = Vec::new();
        for s in stmts {
            if let Stmt::Fn { name, params, ret, body, .. } = s {
                if is_native_eligible(params, ret, body) {
                    to_compile.push(s);
                } else if name == required {
                    return Err(format!("{} is not native-eligible", name));
                }
            }
        }
        if to_compile.is_empty() {
            return Err("no native-eligible functions".into());
        }
        for f in &to_compile {
            let Stmt::Fn { name, params, ret, .. } = f else { unreachable!() };
            let mut sig = self.module().make_signature();
            for (_, t) in params {
                let l = ann_layout(t, &self.layouts)?;
                if matches!(l, LayoutTy::Str) {
                    sig.params.push(AbiParam::new(types::I64));
                    sig.params.push(AbiParam::new(types::I64));
                } else {
                    let (p, _) = Self::abi_of(l, self.module());
                    sig.params.push(p);
                }
            }
            let rl = ann_layout(ret, &self.layouts)?;
            if matches!(rl, LayoutTy::Str) {
                sig.returns.push(AbiParam::new(types::I64));
                sig.returns.push(AbiParam::new(types::I64));
            } else {
                let (p, _) = Self::abi_of(rl, self.module());
                sig.returns.push(p);
            }
            let id = self.module()
                .declare_function(name, Linkage::Export, &sig)
                .map_err(|e| e.to_string())?;
            let params_l: Vec<LayoutTy> = params.iter()
                .map(|(_, t)| ann_layout(t, &self.layouts))
                .collect::<Result<_, _>>()?;
            self.funcs.insert(name.clone(), FnInfo {
                id,
                params: params_l,
                ret: rl,
                has_sig: true,
            });
        }

        // Pass 2: lower each function.
        for f in &to_compile { self.lower_one(f)?; }

        let entry = match entry_pref {
            Some(want) => {
                if !self.funcs.contains_key(want) {
                    return Err(format!("entry function `{}` not found or not native-eligible", want));
                }
                want.to_string()
            }
            None => if self.funcs.contains_key("main") { "main".to_string() } else {
                to_compile.last()
                    .map(|f| if let Stmt::Fn { name, .. } = f { name.clone() } else { unreachable!() })
                    .unwrap_or_else(|| "main".to_string())
            },
        };
        let entry_ret = self.funcs.get(&entry).unwrap().ret;

        if let Backend::Jit(m) = &mut self.backend {
            m.finalize_definitions().map_err(|e| e.to_string())?;
        }

        Ok(CompiledProgram { entry_name: entry, entry_ret })
    }

    fn lower_one(&mut self, f: &Stmt) -> Result<(), String> {
        let Stmt::Fn { name, params, body, ret: _, .. } = f else { unreachable!() };
        let info = self.funcs.get(name).cloned().ok_or("fn not declared")?;

        let mut sig = self.module().make_signature();
        for l in &info.params {
            if matches!(l, LayoutTy::Str) {
                sig.params.push(AbiParam::new(types::I64));
                sig.params.push(AbiParam::new(types::I64));
            } else {
                let (p, _) = Self::abi_of(*l, self.module());
                sig.params.push(p);
            }
        }
        if matches!(info.ret, LayoutTy::Str) {
            sig.returns.push(AbiParam::new(types::I64));
            sig.returns.push(AbiParam::new(types::I64));
        } else {
            let (p, _) = Self::abi_of(info.ret, self.module());
            sig.returns.push(p);
        }

        let mut ctx = self.module().make_context();
        ctx.func.signature = sig;
        ctx.func.name = UserFuncName::user(0, info.id.as_u32());

        let mut fb_ctx = FunctionBuilderContext::new();
        {
            let mut builder = FunctionBuilder::new(&mut ctx.func, &mut fb_ctx);
            let entry = builder.create_block();
            builder.append_block_params_for_function_params(entry);
            builder.switch_to_block(entry);
            builder.seal_block(entry);

            let mut locals: HashMap<String, (Value, LayoutTy)> = HashMap::new();
            let mut bi = 0;
            for ((pname, _), l) in params.iter().zip(info.params.iter()) {
                if matches!(l, LayoutTy::Str) {
                    let ptr = builder.block_params(entry)[bi];
                    bi += 1;
                    let len = builder.block_params(entry)[bi];
                    bi += 1;
                    // Str is stored as a pair; pack into two values.
                    locals.insert(format!("{}__ptr", pname), (ptr, LayoutTy::Scalar(ScalarTy::Int)));
                    locals.insert(format!("{}__len", pname), (len, LayoutTy::Scalar(ScalarTy::Int)));
                } else {
                    let v = builder.block_params(entry)[bi];
                    bi += 1;
                    locals.insert(pname.clone(), (v, *l));
                }
            }

            let ret_lt = info.ret;
            self.lower_block(&mut builder, body, &mut locals, ret_lt)?;
            if !block_filled(&builder, builder.current_block().unwrap()) {
                let zero = builder.ins().iconst(types::I64, 0);
                if matches!(ret_lt, LayoutTy::Str) {
                    let z2 = builder.ins().iconst(types::I64, 0);
                    builder.ins().return_(&[zero, z2]);
                } else {
                    builder.ins().return_(&[zero]);
                }
            }
            builder.seal_all_blocks();
            builder.finalize();
        }

        self.module().define_function(info.id, &mut ctx).map_err(|e| e.to_string())?;
        self.module().clear_context(&mut ctx);
        Ok(())
    }

    fn lower_block(
        &mut self,
        b: &mut FunctionBuilder,
        body: &[Stmt],
        locals: &mut HashMap<String, (Value, LayoutTy)>,
        ret_ty: LayoutTy,
    ) -> Result<(), String> {
        for s in body { self.lower_stmt(b, s, locals, ret_ty)?; }
        Ok(())
    }

    fn lower_stmt(
        &mut self,
        b: &mut FunctionBuilder,
        s: &Stmt,
        locals: &mut HashMap<String, (Value, LayoutTy)>,
        ret_ty: LayoutTy,
    ) -> Result<(), String> {
        match s {
            Stmt::Let { name, ty, value } => {
                if let Expr::StructLit { name: sname, fields, .. } = value {
                    let layout = self.layouts.lookup(sname).cloned()
                        .ok_or_else(|| format!("layout: unknown struct {}", sname))?;
                    let mut field_vals = Vec::new();
                    for (fname, fty) in &layout.fields {
                        let init = fields.iter().find(|(n, _)| n == fname)
                            .ok_or_else(|| format!("missing field {}", fname))?;
                        let (v, _) = self.lower_expr(b, &init.1, locals)?;
                        field_vals.push((fname.clone(), v, *fty));
                    }
                    // Store struct fields as individual locals keyed `name.field`.
                    for (fname, v, fty) in field_vals {
                        locals.insert(format!("{}.{}", name, fname), (v, fty));
                    }
                    locals.insert(format!("{}__struct", name), (b.ins().iconst(types::I64, 0), LayoutTy::Unit));
                    return Ok(());
                }
                let (v, t) = self.lower_expr(b, value, locals)?;
                let ann = ty.as_ref()
                    .map(|a| ann_layout(&Some(a.clone()), &self.layouts))
                    .transpose()?
                    .unwrap_or(t);
                if matches!(ann, LayoutTy::Str) {
                    match value {
                        Expr::Str(lit) => {
                            let len = b.ins().iconst(types::I64, lit.len() as i64);
                            locals.insert(format!("{}__len", name), (len, LayoutTy::Scalar(ScalarTy::Int)));
                        }
                        Expr::Ident(m) => {
                            if let Some((lv, lt)) = locals.get(&format!("{}__len", m)).cloned() {
                                locals.insert(format!("{}__len", name), (lv, lt));
                            }
                        }
                        _ => {}
                    }
                }
                locals.insert(name.clone(), (v, ann));
                Ok(())
            }
            Stmt::Expr(Expr::Assign { target, value }) => {
                if let Expr::Ident(n) = &**target {
                    let (v, t) = self.lower_expr(b, value, locals)?;
                    if let Some((slot, _)) = locals.get_mut(n) { *slot = v; }
                    let _ = t;
                    Ok(())
                } else if let Expr::Member { obj, name } = &**target {
                    if let Expr::Ident(root) = &**obj {
                        let (v, t) = self.lower_expr(b, value, locals)?;
                        let key = format!("{}.{}", root, name);
                        locals.insert(key, (v, t));
                        return Ok(());
                    }
                    Err("native assign: complex target".into())
                } else {
                    Err("native assign: unsupported target".into())
                }
            }
            Stmt::Expr(e) => { let _ = self.lower_expr(b, e, locals)?; Ok(()) }
            Stmt::Return(Some(e)) => {
                let (v, _) = self.lower_expr(b, e, locals)?;
                b.ins().return_(&[v]);
                Ok(())
            }
            Stmt::Return(None) => {
                let zero = b.ins().iconst(types::I64, 0);
                if matches!(ret_ty, LayoutTy::Str) {
                    let z2 = b.ins().iconst(types::I64, 0);
                    b.ins().return_(&[zero, z2]);
                } else {
                    b.ins().return_(&[zero]);
                }
                Ok(())
            }
            Stmt::If { cond, then, els } => {
                let (cv, _) = self.lower_expr(b, cond, locals)?;
                let then_blk = b.create_block();
                let else_blk = b.create_block();
                let merge = b.create_block();
                b.ins().brif(cv, then_blk, &[], else_blk, &[]);
                b.switch_to_block(then_blk);
                self.lower_block(b, then, locals, ret_ty)?;
                if !block_filled(&b, b.current_block().unwrap()) { b.ins().jump(merge, &[]); }
                b.switch_to_block(else_blk);
                if let Some(e) = els { self.lower_block(b, e, locals, ret_ty)?; }
                if !block_filled(&b, b.current_block().unwrap()) { b.ins().jump(merge, &[]); }
                b.switch_to_block(merge);
                Ok(())
            }
            Stmt::While { cond, body } => {
                let head = b.create_block();
                let body_blk = b.create_block();
                let exit = b.create_block();
                b.ins().jump(head, &[]);
                b.switch_to_block(head);
                let (cv, _) = self.lower_expr(b, cond, locals)?;
                b.ins().brif(cv, body_blk, &[], exit, &[]);
                b.switch_to_block(body_blk);
                self.lower_block(b, body, locals, ret_ty)?;
                if !block_filled(&b, b.current_block().unwrap()) { b.ins().jump(head, &[]); }
                b.switch_to_block(exit);
                Ok(())
            }
            _ => Err("native: unsupported statement".into()),
        }
    }

    fn lower_expr(
        &mut self,
        b: &mut FunctionBuilder,
        e: &Expr,
        locals: &HashMap<String, (Value, LayoutTy)>,
    ) -> Result<(Value, LayoutTy), String> {
        match e {
            Expr::Int(i)   => Ok((b.ins().iconst(types::I64, *i), LayoutTy::Scalar(ScalarTy::Int))),
            Expr::Float(f) => Ok((b.ins().f64const(*f), LayoutTy::Scalar(ScalarTy::Float))),
            Expr::Bool(v)  => Ok((b.ins().iconst(types::I8, if *v { 1 } else { 0 }), LayoutTy::Scalar(ScalarTy::Bool))),
            Expr::Str(s)   => {
                // String literals are emitted as static data objects
                // (interned by content); the value is the data address.
                // The length travels separately: `print` resolves it
                // from the literal, `let` stores it as `name__len`.
                if s.is_empty() {
                    let ptr = b.ins().iconst(types::I64, 0);
                    Ok((ptr, LayoutTy::Str))
                } else {
                    let ptr = self.str_literal_addr(b, s)?;
                    Ok((ptr, LayoutTy::Str))
                }
            }
            Expr::Ident(n) => {
                if let Some((v, t)) = locals.get(n) {
                    return Ok((*v, *t));
                }
                Err(format!("native: undefined {}", n))
            }
            Expr::Unary { op, rhs } => {
                let (v, t) = self.lower_expr(b, rhs, locals)?;
                match op {
                    UnOp::Neg => match t {
                        LayoutTy::Scalar(ScalarTy::Int)   => Ok((b.ins().ineg(v), t)),
                        LayoutTy::Scalar(ScalarTy::Float) => Ok((b.ins().fneg(v), t)),
                        _ => Err("native: cannot negate".into()),
                    },
                    UnOp::Not => Ok((b.ins().bxor_imm(v, 1), LayoutTy::Scalar(ScalarTy::Bool))),
                    UnOp::Deref => Err("native: deref not supported".into()),
                }
            }
            Expr::Binary { op, lhs, rhs } => {
                let (a, at) = self.lower_expr(b, lhs, locals)?;
                let (bv, _bt) = self.lower_expr(b, rhs, locals)?;
                let v = match (op, at) {
                    (BinOp::Add, LayoutTy::Scalar(ScalarTy::Int))   => b.ins().iadd(a, bv),
                    (BinOp::Sub, LayoutTy::Scalar(ScalarTy::Int))   => b.ins().isub(a, bv),
                    (BinOp::Mul, LayoutTy::Scalar(ScalarTy::Int))   => b.ins().imul(a, bv),
                    (BinOp::Div, LayoutTy::Scalar(ScalarTy::Int))   => b.ins().sdiv(a, bv),
                    (BinOp::Add, LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fadd(a, bv),
                    (BinOp::Sub, LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fsub(a, bv),
                    (BinOp::Mul, LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fmul(a, bv),
                    (BinOp::Div, LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fdiv(a, bv),
                    (BinOp::Lt,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::SignedLessThan, a, bv),
                    (BinOp::Gt,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::SignedGreaterThan, a, bv),
                    (BinOp::Le,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::SignedLessThanOrEqual, a, bv),
                    (BinOp::Ge,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::SignedGreaterThanOrEqual, a, bv),
                    (BinOp::Eq,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::Equal, a, bv),
                    (BinOp::Ne,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::NotEqual, a, bv),
                    (BinOp::And, LayoutTy::Scalar(ScalarTy::Bool))  => b.ins().band(a, bv),
                    (BinOp::Or,  LayoutTy::Scalar(ScalarTy::Bool))  => b.ins().bor(a, bv),
                    (op, t) => return Err(format!("native: unsupported {:?} on {:?}", op, t)),
                };
                let rt = match op {
                    BinOp::Lt | BinOp::Gt | BinOp::Le | BinOp::Ge
                    | BinOp::Eq | BinOp::Ne
                    | BinOp::And | BinOp::Or => LayoutTy::Scalar(ScalarTy::Bool),
                    _ => at,
                };
                Ok((v, rt))
            }
            Expr::Call { callee, args, .. } => {
                let Expr::Ident(fname) = &**callee else {
                    return Err("native: only direct calls supported".into());
                };
                // Builtins first.
                match fname.as_str() {
                    "print" => {
                        if args.len() != 1 { return Err("print expects 1 arg".into()); }
                        let (v, t) = self.lower_expr(b, &args[0], locals)?;
                        // Freestanding kernels have no stdout: print
                        // goes to the COM1 serial console instead.
                        let fs = self.freestanding;
                        let call = match t {
                            LayoutTy::Scalar(ScalarTy::Int) => {
                                let sym = if fs { "rept_serial_print_i64" } else { "rept_print_i64" };
                                let ext = self.declare_ext(sym, &[types::I64], &[]);
                                let f = self.module().declare_func_in_func(ext, b.func);
                                b.ins().call(f, &[v])
                            }
                            LayoutTy::Scalar(ScalarTy::Float) => {
                                let sym = if fs { "rept_serial_print_f64" } else { "rept_print_f64" };
                                let ext = self.declare_ext(sym, &[types::F64], &[]);
                                let f = self.module().declare_func_in_func(ext, b.func);
                                b.ins().call(f, &[v])
                            }
                            LayoutTy::Scalar(ScalarTy::Bool) => {
                                let sym = if fs { "rept_serial_print_bool" } else { "rept_print_bool" };
                                let ext = self.declare_ext(sym, &[types::I8], &[]);
                                let f = self.module().declare_func_in_func(ext, b.func);
                                b.ins().call(f, &[v])
                            }
                            LayoutTy::Str => {
                                let len = Self::str_arg_len(b, &args[0], locals)?;
                                let sym = if fs { "rept_serial_print_str" } else { "rept_print_str" };
                                let ext = self.declare_ext(sym, &[types::I64, types::I64], &[]);
                                let f = self.module().declare_func_in_func(ext, b.func);
                                b.ins().call(f, &[v, len])
                            }
                            _ => return Err("print: unsupported type".into()),
                        };
                        let _ = call;
                        Ok((b.ins().iconst(types::I64, 0), LayoutTy::Unit))
                    }
                    "hlt" | "cli" | "sti" | "serial_init" => {
                        if !self.freestanding {
                            return Err(format!("`{}` is only available in freestanding (--os) mode", fname));
                        }
                        if !args.is_empty() { return Err(format!("{} expects 0 args", fname)); }
                        let sym = match fname.as_str() {
                            "hlt" => "rept_hlt",
                            "cli" => "rept_cli",
                            "sti" => "rept_sti",
                            _ => "rept_serial_init",
                        };
                        let ext = self.declare_ext(sym, &[], &[]);
                        let f = self.module().declare_func_in_func(ext, b.func);
                        b.ins().call(f, &[]);
                        Ok((b.ins().iconst(types::I64, 0), LayoutTy::Unit))
                    }
                    "alloc" => {
                        if args.len() != 1 { return Err("alloc expects 1 arg".into()); }
                        let (v, _) = self.lower_expr(b, &args[0], locals)?;
                        let ext = self.declare_ext("rept_alloc", &[types::I64], &[types::I64]);
                        let f = self.module().declare_func_in_func(ext, b.func);
                        let call = b.ins().call(f, &[v]);
                        let r = b.inst_results(call)[0];
                        Ok((r, LayoutTy::Scalar(ScalarTy::Int)))
                    }
                    "free" => {
                        if args.len() != 1 { return Err("free expects 1 arg".into()); }
                        let (v, _) = self.lower_expr(b, &args[0], locals)?;
                        let ext = self.declare_ext("rept_free", &[types::I64], &[]);
                        let f = self.module().declare_func_in_func(ext, b.func);
                        b.ins().call(f, &[v]);
                        Ok((b.ins().iconst(types::I64, 0), LayoutTy::Unit))
                    }
                    _ => {
                        let info = self.funcs.get(fname.as_str()).cloned()
                            .ok_or_else(|| format!("native: unknown fn {}", fname))?;
                        let mut vals = Vec::new();
                        for a in args {
                            let (v, _) = self.lower_expr(b, a, locals)?;
                            vals.push(v);
                        }
                        let fref = self.module().declare_func_in_func(info.id, b.func);
                        let call = b.ins().call(fref, &vals);
                        let result = b.inst_results(call)[0];
                        Ok((result, info.ret))
                    }
                }
            }
            Expr::StructLit { .. } => {
                Err("native: struct literals only valid on the RHS of a let".into())
            }
            Expr::Member { obj, name } => {
                let Expr::Ident(root) = &**obj else {
                    return Err("native: member access on non-identifier".into());
                };
                let key = format!("{}.{}", root, name);
                if let Some(v) = locals.get(&key).cloned() { return Ok(v); }
                // A `MemoryMap` parameter is a raw pointer; its computed
                // fields lower to freestanding runtime helpers that walk
                // the bootloader's region array (same semantics as the
                // interpreter: usable_bytes sums kind==1 lengths).
                if let Some((ptr, LayoutTy::Ptr)) = locals.get(root).cloned() {
                    if !self.freestanding {
                        return Err("MemoryMap fields are only available in freestanding (--os) mode".into());
                    }
                    let sym = match name.as_str() {
                        "usable_bytes" => "rept_mmap_usable_bytes",
                        "total_bytes" => "rept_mmap_total_bytes",
                        _ => return Err(format!("MemoryMap has no native field `{}` (entries is a list and is not supported natively)", name)),
                    };
                    let ext = self.declare_ext(sym, &[types::I64], &[types::I64]);
                    let f = self.module().declare_func_in_func(ext, b.func);
                    let call = b.ins().call(f, &[ptr]);
                    let r = b.inst_results(call)[0];
                    return Ok((r, LayoutTy::Scalar(ScalarTy::Int)));
                }
                Err(format!("native: unknown field {}", key))
            }
            Expr::ManualBlock { body } => {
                let mut local = locals.clone();
                self.lower_block(b, body, &mut local, LayoutTy::Unit)?;
                Ok((b.ins().iconst(types::I64, 0), LayoutTy::Unit))
            }
            Expr::ArenaBlock { .. } =>
                Err("native: arena blocks are interpreted in v0.9".into()),
            _ => Err("native: unsupported expression".into()),
        }
    }

    /// Emit a string literal as a static data object (interned by
    /// content) and return its address.
    fn str_literal_addr(&mut self, b: &mut FunctionBuilder, s: &str) -> Result<Value, String> {
        let id = match self.str_data.get(s) {
            Some(id) => *id,
            None => {
                let name = format!("rept_str_{}", self.str_counter);
                self.str_counter += 1;
                let id = self.module()
                    .declare_data(&name, Linkage::Local, false, false)
                    .map_err(|e| e.to_string())?;
                let mut ctx = DataDescription::new();
                ctx.define(s.as_bytes().to_vec().into_boxed_slice());
                self.module().define_data(id, &ctx).map_err(|e| e.to_string())?;
                self.str_data.insert(s.to_string(), id);
                id
            }
        };
        let gv = self.module().declare_data_in_func(id, b.func);
        Ok(b.ins().global_value(types::I64, gv))
    }

    /// Resolve the length of a string argument to `print`: literals
    /// carry it directly; variables read their `name__len` local
    /// (recorded for parameters and `let` bindings).
    fn str_arg_len(
        b: &mut FunctionBuilder,
        arg: &Expr,
        locals: &HashMap<String, (Value, LayoutTy)>,
    ) -> Result<Value, String> {
        match arg {
            Expr::Str(s) => Ok(b.ins().iconst(types::I64, s.len() as i64)),
            Expr::Ident(n) => locals.get(&format!("{}__len", n)).map(|(v, _)| *v)
                .ok_or_else(|| format!("print: string length unknown for `{}`", n)),
            _ => Err("print: can only print string literals and string variables".into()),
        }
    }

    fn declare_ext(&mut self, name: &str, params: &[Type], rets: &[Type]) -> FuncId {
        let mut sig = self.module().make_signature();
        for p in params { sig.params.push(AbiParam::new(*p)); }
        for r in rets   { sig.returns.push(AbiParam::new(*r)); }
        // Import linkage: resolved by the C shim at link time.
        self.module()
            .declare_function(name, Linkage::Import, &sig)
            .expect("declare_ext failed")
    }
}

fn ann_layout(t: &Option<TypeAnn>, layouts: &LayoutTable) -> Result<LayoutTy, String> {
    match t {
        Some(TypeAnn::Int)   => Ok(LayoutTy::Scalar(ScalarTy::Int)),
        Some(TypeAnn::Float) => Ok(LayoutTy::Scalar(ScalarTy::Float)),
        Some(TypeAnn::Bool)  => Ok(LayoutTy::Scalar(ScalarTy::Bool)),
        Some(TypeAnn::Str)   => Ok(LayoutTy::Str),
        Some(TypeAnn::Struct { name, .. }) if name == "MemoryMap" => Ok(LayoutTy::Ptr),
        Some(TypeAnn::Struct { name, .. }) => {
            layouts.lookup(name)
                .map(|s| LayoutTy::Struct(usize::MAX - s.size)) // mark by size
                .ok_or_else(|| format!("unknown struct {}", name))
        }
        other => Err(format!("unsupported type {:?}", other)),
    }
}

#[allow(dead_code)]
fn _unused(s: ScalarTy) -> ScalarTy { let _ = ty_to_scalar; s }

