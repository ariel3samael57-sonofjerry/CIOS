//! General Cranelift codegen for the native subset (see `lower.rs`
//! for what is eligible).
//!
//! Values: scalars are single SSA values; `Str` is a (pointer,
//! byte-length) pair, and the length travels with the value (see
//! `Val`), so string-returning calls, `let` bindings, `print`,
//! `length`, and calls with `Str` parameters never lose it. Structs
//! are stored as individual locals keyed `name.field` (plus a
//! `name__struct` marker carrying the layout index); there is no
//! struct value, so structs cannot be passed to functions or
//! returned yet. The last expression of a function body is its
//! return value, as in the interpreter.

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

/// A lowered value: the Cranelift value, its layout type, and — for
/// `Str` values — the byte-length value. Literals, variables, and
/// calls that return `Str` all carry a length; a `Str` without one
/// is a compile error at the use site, never a silent wrong length.
#[derive(Clone, Copy)]
pub(crate) struct Val {
    v: Value,
    ty: LayoutTy,
    len: Option<Value>,
}

impl Val {
    fn new(v: Value, ty: LayoutTy) -> Self {
        Val { v, ty, len: None }
    }

    fn str(v: Value, len: Value) -> Self {
        Val { v, ty: LayoutTy::Str, len: Some(len) }
    }

    fn unit(v: Value) -> Self {
        Val { v, ty: LayoutTy::Unit, len: None }
    }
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

/// Host C runtime (csrc/runtime.c), declared so the JIT can
/// register the symbols by address. Taking their address also forces
/// the linker to pull the archive members in: nothing else in Rust
/// references them, so without this the linker drops them and the JIT
/// fails to resolve them at runtime.
#[repr(C)]
struct CReptStr {
    ptr: *const u8,
    len: i64,
}

extern "C" {
    fn rept_print_i64(v: i64);
    fn rept_print_f64(v: f64);
    fn rept_print_bool(v: i8);
    fn rept_print_str(s: CReptStr);
    fn rept_str_len(s: CReptStr) -> i64;
    fn rept_str_eq(a: CReptStr, b: CReptStr) -> i8;
    fn rept_str_concat(a: CReptStr, b: CReptStr) -> CReptStr;
    fn rept_int_to_str(v: i64) -> CReptStr;
    fn rept_float_to_str(v: f64) -> CReptStr;
    fn rept_bool_to_str(v: i8) -> CReptStr;
    fn rept_alloc(n: i64) -> *mut u8;
    fn rept_free(p: *mut u8);
}

impl Compiler {
    pub fn new_jit() -> Result<Self, String> {
        let mut flags = settings::builder();
        flags.set("use_colocated_libcalls", "false").map_err(|e| e.to_string())?;
        flags.set("is_pic", "false").map_err(|e| e.to_string())?;
        let isa_builder = cranelift_native::builder().map_err(|e| e.to_string())?;
        let isa = isa_builder.finish(settings::Flags::new(flags)).map_err(|e| e.to_string())?;
        let mut jit_builder = JITBuilder::with_isa(isa, default_libcall_names());
        // The JIT resolves imported runtime symbols by name; register
        // them by address (see the extern block above).
        jit_builder.symbol("rept_print_i64", rept_print_i64 as *const u8);
        jit_builder.symbol("rept_print_f64", rept_print_f64 as *const u8);
        jit_builder.symbol("rept_print_bool", rept_print_bool as *const u8);
        jit_builder.symbol("rept_print_str", rept_print_str as *const u8);
        jit_builder.symbol("rept_str_len", rept_str_len as *const u8);
        jit_builder.symbol("rept_str_eq", rept_str_eq as *const u8);
        jit_builder.symbol("rept_str_concat", rept_str_concat as *const u8);
        jit_builder.symbol("rept_int_to_str", rept_int_to_str as *const u8);
        jit_builder.symbol("rept_float_to_str", rept_float_to_str as *const u8);
        jit_builder.symbol("rept_bool_to_str", rept_bool_to_str as *const u8);
        jit_builder.symbol("rept_alloc", rept_alloc as *const u8);
        jit_builder.symbol("rept_free", rept_free as *const u8);
        let module = JITModule::new(jit_builder);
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

    /// Cranelift type of a layout type, for block parameters.
    fn cl_type(l: LayoutTy) -> Type {
        match l {
            LayoutTy::Scalar(ScalarTy::Int)   => types::I64,
            LayoutTy::Scalar(ScalarTy::Float) => types::F64,
            LayoutTy::Scalar(ScalarTy::Bool)  => types::I8,
            _ => types::I64, // Str pointer, Ptr, Struct pointer, Unit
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
            // The last expression of the body is the return value, as
            // in the interpreter; anything else falls through to the
            // zero return below.
            self.lower_block_tail(&mut builder, body, &mut locals, ret_lt)?;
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

}
impl Compiler {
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

    /// Lower a block in tail position: all statements but the last
    /// normally, the last as a tail statement (an expression becomes
    /// the return value, an `if` returns from its branches).
    fn lower_block_tail(
        &mut self,
        b: &mut FunctionBuilder,
        body: &[Stmt],
        locals: &mut HashMap<String, (Value, LayoutTy)>,
        ret_ty: LayoutTy,
    ) -> Result<(), String> {
        if body.is_empty() { return Ok(()); }
        let (init, last) = body.split_at(body.len() - 1);
        for s in init { self.lower_stmt(b, s, locals, ret_ty)?; }
        self.lower_tail_stmt(b, &last[0], locals, ret_ty)
    }

    fn lower_tail_stmt(
        &mut self,
        b: &mut FunctionBuilder,
        s: &Stmt,
        locals: &mut HashMap<String, (Value, LayoutTy)>,
        ret_ty: LayoutTy,
    ) -> Result<(), String> {
        match s {
            Stmt::Expr(e) => {
                let val = self.lower_expr(b, e, locals)?;
                self.emit_return(b, val, ret_ty)
            }
            Stmt::If { cond, then, els } => {
                self.lower_if(b, cond, then, els, locals, ret_ty, true)
            }
            _ => self.lower_stmt(b, s, locals, ret_ty),
        }
    }

    /// Emit `return` for a lowered value: `Str` returns (ptr, len),
    /// `Unit` returns zero(s), everything else returns the value.
    fn emit_return(
        &mut self,
        b: &mut FunctionBuilder,
        val: Val,
        ret_ty: LayoutTy,
    ) -> Result<(), String> {
        match val.ty {
            LayoutTy::Str => {
                if !matches!(ret_ty, LayoutTy::Str) {
                    return Err("native: return type mismatch: function does not return Str".into());
                }
                let len = val.len
                    .ok_or("native: cannot return a string without a known length")?;
                b.ins().return_(&[val.v, len]);
                Ok(())
            }
            LayoutTy::Unit => {
                let zero = b.ins().iconst(types::I64, 0);
                if matches!(ret_ty, LayoutTy::Str) {
                    let z2 = b.ins().iconst(types::I64, 0);
                    b.ins().return_(&[zero, z2]);
                } else {
                    b.ins().return_(&[zero]);
                }
                Ok(())
            }
            _ => {
                if matches!(ret_ty, LayoutTy::Str) {
                    return Err("native: return type mismatch: function returns Str".into());
                }
                b.ins().return_(&[val.v]);
                Ok(())
            }
        }
    }

    fn lower_if(
        &mut self,
        b: &mut FunctionBuilder,
        cond: &Expr,
        then: &[Stmt],
        els: &Option<Vec<Stmt>>,
        locals: &mut HashMap<String, (Value, LayoutTy)>,
        ret_ty: LayoutTy,
        tail: bool,
    ) -> Result<(), String> {
        let cv = self.lower_expr(b, cond, locals)?.v;
        let then_blk = b.create_block();
        let else_blk = b.create_block();
        let merge = b.create_block();
        b.ins().brif(cv, then_blk, &[], else_blk, &[]);
        b.switch_to_block(then_blk);
        if tail { self.lower_block_tail(b, then, locals, ret_ty)?; }
        else { self.lower_block(b, then, locals, ret_ty)?; }
        if !block_filled(b, b.current_block().unwrap()) { b.ins().jump(merge, &[]); }
        b.switch_to_block(else_blk);
        if let Some(e) = els {
            if tail { self.lower_block_tail(b, e, locals, ret_ty)?; }
            else { self.lower_block(b, e, locals, ret_ty)?; }
        }
        if !block_filled(b, b.current_block().unwrap()) { b.ins().jump(merge, &[]); }
        b.switch_to_block(merge);
        Ok(())
    }

    /// Lower a `while` loop with loop-carried variables.
    ///
    /// The head block takes one block parameter per local assigned in
    /// the body (plus their `__len` companions for strings), so the
    /// condition sees each iteration's values and assignments are
    /// visible after the loop. Without this, `while i < 10 { i = i+1 }`
    /// would loop forever on the pre-loop value of `i`.
    fn lower_while(
        &mut self,
        b: &mut FunctionBuilder,
        cond: &Expr,
        body: &[Stmt],
        locals: &mut HashMap<String, (Value, LayoutTy)>,
        ret_ty: LayoutTy,
    ) -> Result<(), String> {
        let carried = carried_locals(body, locals);
        let head = b.create_block();
        let body_blk = b.create_block();
        let exit = b.create_block();
        for k in &carried {
            b.append_block_param(head, Self::cl_type(locals[k].1));
        }
        let entry_vals: Vec<Value> = carried.iter().map(|k| locals[k].0).collect();
        b.ins().jump(head, &entry_vals);
        b.switch_to_block(head);
        for (i, k) in carried.iter().enumerate() {
            let v = b.block_params(head)[i];
            let ty = locals[k].1;
            locals.insert(k.clone(), (v, ty));
        }
        let cv = self.lower_expr(b, cond, locals)?.v;
        b.ins().brif(cv, body_blk, &[], exit, &[]);
        b.switch_to_block(body_blk);
        self.lower_block(b, body, locals, ret_ty)?;
        if !block_filled(b, b.current_block().unwrap()) {
            let back: Vec<Value> = carried.iter().map(|k| locals[k].0).collect();
            b.ins().jump(head, &back);
        }
        b.switch_to_block(exit);
        // After the loop, carried locals hold the head's
        // (last-iteration) values; the body's values do not dominate
        // the exit block.
        for (i, k) in carried.iter().enumerate() {
            let v = b.block_params(head)[i];
            let ty = locals[k].1;
            locals.insert(k.clone(), (v, ty));
        }
        Ok(())
    }

    /// Lower `for var in start..end` (or `start..=end`) as a counter
    /// loop. Only ranges are supported; other iterables are lists,
    /// which the native backend cannot represent.
    fn lower_for(
        &mut self,
        b: &mut FunctionBuilder,
        var: &str,
        iter: &Expr,
        body: &[Stmt],
        locals: &mut HashMap<String, (Value, LayoutTy)>,
        ret_ty: LayoutTy,
    ) -> Result<(), String> {
        let Expr::Range { start, end, inclusive } = iter else {
            return Err("native: for loops only support ranges (start..end)".into());
        };
        let start_v = self.lower_expr(b, start, locals)?;
        let end_v = self.lower_expr(b, end, locals)?;
        if !matches!(start_v.ty, LayoutTy::Scalar(ScalarTy::Int))
            || !matches!(end_v.ty, LayoutTy::Scalar(ScalarTy::Int)) {
            return Err("native: for range bounds must be Int".into());
        }
        // Carried locals, excluding the loop variable itself: the
        // interpreter re-binds it each iteration, so an assignment to
        // it inside the body does not affect the next iteration.
        let mut carried = carried_locals(body, locals);
        carried.retain(|k| k != var);

        let head = b.create_block();
        let body_blk = b.create_block();
        let exit = b.create_block();
        // Block params: loop counter first, then carried locals.
        b.append_block_param(head, types::I64);
        for k in &carried {
            b.append_block_param(head, Self::cl_type(locals[k].1));
        }
        let mut entry_vals = vec![start_v.v];
        entry_vals.extend(carried.iter().map(|k| locals[k].0));
        b.ins().jump(head, &entry_vals);
        b.switch_to_block(head);
        let counter = b.block_params(head)[0];
        let saved_var = locals.insert(var.to_string(), (counter, LayoutTy::Scalar(ScalarTy::Int)));
        for (i, k) in carried.iter().enumerate() {
            let v = b.block_params(head)[i + 1];
            let ty = locals[k].1;
            locals.insert(k.clone(), (v, ty));
        }
        let cc = if *inclusive { IntCC::SignedLessThanOrEqual } else { IntCC::SignedLessThan };
        let cv = b.ins().icmp(cc, counter, end_v.v);
        b.ins().brif(cv, body_blk, &[], exit, &[]);
        b.switch_to_block(body_blk);
        self.lower_block(b, body, locals, ret_ty)?;
        if !block_filled(b, b.current_block().unwrap()) {
            let one = b.ins().iconst(types::I64, 1);
            let next = b.ins().iadd(counter, one);
            let mut back = vec![next];
            back.extend(carried.iter().map(|k| locals[k].0));
            b.ins().jump(head, &back);
        }
        b.switch_to_block(exit);
        for (i, k) in carried.iter().enumerate() {
            let v = b.block_params(head)[i + 1];
            let ty = locals[k].1;
            locals.insert(k.clone(), (v, ty));
        }
        match saved_var {
            Some(old) => { locals.insert(var.to_string(), old); }
            None => { locals.remove(var); }
        }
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
                    let idx = self.layouts.index_of(sname)
                        .ok_or_else(|| format!("layout: unknown struct {}", sname))?;
                    let mut field_vals = Vec::new();
                    for (fname, fty) in &layout.fields {
                        let init = fields.iter().find(|(n, _)| n == fname)
                            .ok_or_else(|| format!("missing field {}", fname))?;
                        let fv = self.lower_expr(b, &init.1, locals)?;
                        field_vals.push((fname.clone(), fv, *fty));
                    }
                    // Store struct fields as individual locals keyed `name.field`
                    // (plus `name.field__len` for string fields). The
                    // `name__struct` marker carries the layout index so
                    // `print(name)` can find the field list.
                    for (fname, fv, fty) in field_vals {
                        let key = format!("{}.{}", name, fname);
                        if let Some(len) = fv.len {
                            locals.insert(format!("{}__len", key), (len, LayoutTy::Scalar(ScalarTy::Int)));
                        }
                        locals.insert(key, (fv.v, fty));
                    }
                    locals.insert(format!("{}__struct", name), (b.ins().iconst(types::I64, 0), LayoutTy::Struct(idx)));
                    return Ok(());
                }
                let val = self.lower_expr(b, value, locals)?;
                // The parser marks unannotated lets `Some(Inferred)`;
                // those take the value's type.
                let ann = match ty.as_ref() {
                    Some(TypeAnn::Inferred) | None => val.ty,
                    Some(a) => ann_layout(&Some(a.clone()), &self.layouts)?,
                };
                if matches!(ann, LayoutTy::Str) {
                    if let Some(len) = val.len {
                        locals.insert(format!("{}__len", name), (len, LayoutTy::Scalar(ScalarTy::Int)));
                    }
                }
                locals.insert(name.clone(), (val.v, ann));
                Ok(())
            }
            Stmt::Expr(Expr::Assign { target, value }) => {
                if let Expr::Ident(n) = &**target {
                    let val = self.lower_expr(b, value, locals)?;
                    if locals.contains_key(&format!("{}__ptr", n)) {
                        // Assigning to a Str parameter: update pointer + length.
                        locals.insert(format!("{}__ptr", n), (val.v, LayoutTy::Scalar(ScalarTy::Int)));
                        if let Some(len) = val.len {
                            locals.insert(format!("{}__len", n), (len, LayoutTy::Scalar(ScalarTy::Int)));
                        }
                        return Ok(());
                    }
                    if !locals.contains_key(n) {
                        return Err(format!("native: assignment to undefined {}", n));
                    }
                    if let Some((slot, _)) = locals.get_mut(n) { *slot = val.v; }
                    if matches!(val.ty, LayoutTy::Str) {
                        if let Some(len) = val.len {
                            locals.insert(format!("{}__len", n), (len, LayoutTy::Scalar(ScalarTy::Int)));
                        }
                    }
                    Ok(())
                } else if let Expr::Member { obj, name } = &**target {
                    if let Expr::Ident(root) = &**obj {
                        let val = self.lower_expr(b, value, locals)?;
                        let key = format!("{}.{}", root, name);
                        locals.insert(key.clone(), (val.v, val.ty));
                        if matches!(val.ty, LayoutTy::Str) {
                            if let Some(len) = val.len {
                                locals.insert(format!("{}__len", key), (len, LayoutTy::Scalar(ScalarTy::Int)));
                            }
                        }
                        return Ok(());
                    }
                    Err("native assign: complex target (only `x` and `p.field` are supported)".into())
                } else {
                    Err("native assign: unsupported target (only `x` and `p.field` are supported; `*p` needs a borrow representation)".into())
                }
            }
            Stmt::Expr(e) => { let _ = self.lower_expr(b, e, locals)?; Ok(()) }
            Stmt::Return(Some(e)) => {
                let val = self.lower_expr(b, e, locals)?;
                self.emit_return(b, val, ret_ty)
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
                self.lower_if(b, cond, then, els, locals, ret_ty, false)
            }
            Stmt::While { cond, body } => {
                self.lower_while(b, cond, body, locals, ret_ty)
            }
            Stmt::For { var, iter, body } => {
                self.lower_for(b, var, iter, body, locals, ret_ty)
            }
            Stmt::Fn { name, .. } => {
                Err(format!("native: nested fn '{}' is not supported (no closure conversion)", name))
            }
            Stmt::Agent { name, .. } => {
                Err(format!("native: agent '{}' must be top-level (agents are interpreted)", name))
            }
            Stmt::Struct { name, .. } => {
                Err(format!("native: struct '{}' must be top-level", name))
            }
        }
    }
}

/// Local keys assigned anywhere inside `body` (recursively): `x` for
/// `x = ...`, `p.f` for `p.f = ...`. Loops carry these as block
/// parameters so assignments inside the loop are visible to the next
/// iteration's condition. Only keys that exist at loop entry are
/// carried; a name assigned but never defined is reported when the
/// body is lowered. String locals also carry their `__len`.
fn carried_locals(body: &[Stmt], locals: &HashMap<String, (Value, LayoutTy)>) -> Vec<String> {
    fn scan(body: &[Stmt], out: &mut Vec<String>) {
        for s in body {
            match s {
                Stmt::Expr(Expr::Assign { target, .. }) => match &**target {
                    Expr::Ident(n) => out.push(n.clone()),
                    Expr::Member { obj, name } => {
                        if let Expr::Ident(root) = &**obj {
                            out.push(format!("{}.{}", root, name));
                        }
                    }
                    _ => {}
                },
                Stmt::If { then, els, .. } => {
                    scan(then, out);
                    if let Some(els) = els { scan(els, out); }
                }
                Stmt::While { body, .. } | Stmt::For { body, .. } => scan(body, out),
                Stmt::Expr(Expr::ManualBlock { body })
                | Stmt::Expr(Expr::ArenaBlock { body }) => scan(body, out),
                _ => {}
            }
        }
    }
    let mut keys = Vec::new();
    scan(body, &mut keys);
    keys.sort();
    keys.dedup();
    keys.retain(|k| locals.contains_key(k.as_str()));
    let mut lens = Vec::new();
    for k in &keys {
        let lk = format!("{}__len", k);
        if locals.contains_key(&lk) { lens.push(lk); }
    }
    keys.extend(lens);
    keys
}

impl Compiler {
    fn lower_expr(
        &mut self,
        b: &mut FunctionBuilder,
        e: &Expr,
        locals: &HashMap<String, (Value, LayoutTy)>,
    ) -> Result<Val, String> {
        match e {
            Expr::Int(i)   => Ok(Val::new(b.ins().iconst(types::I64, *i), LayoutTy::Scalar(ScalarTy::Int))),
            Expr::Float(f) => Ok(Val::new(b.ins().f64const(*f), LayoutTy::Scalar(ScalarTy::Float))),
            Expr::Bool(v)  => Ok(Val::new(b.ins().iconst(types::I8, if *v { 1 } else { 0 }), LayoutTy::Scalar(ScalarTy::Bool))),
            Expr::Nil      => Ok(Val::unit(b.ins().iconst(types::I64, 0))),
            Expr::Str(s)   => {
                // String literals are emitted as static data objects
                // (interned by content); the value is the data address
                // and the length is the literal's byte length.
                if s.is_empty() {
                    let ptr = b.ins().iconst(types::I64, 0);
                    let len = b.ins().iconst(types::I64, 0);
                    Ok(Val::str(ptr, len))
                } else {
                    let ptr = self.str_literal_addr(b, s)?;
                    let len = b.ins().iconst(types::I64, s.len() as i64);
                    Ok(Val::str(ptr, len))
                }
            }
            Expr::Ident(n) => {
                if let Some((v, t)) = locals.get(n) {
                    let len = if matches!(t, LayoutTy::Str) {
                        locals.get(&format!("{}__len", n)).map(|(v, _)| *v)
                    } else { None };
                    return Ok(Val { v: *v, ty: *t, len });
                }
                // String parameters are stored as `name__ptr`/`name__len`.
                if let Some((ptr, _)) = locals.get(&format!("{}__ptr", n)) {
                    let len = locals.get(&format!("{}__len", n)).map(|(v, _)| *v);
                    return Ok(Val { v: *ptr, ty: LayoutTy::Str, len });
                }
                if locals.contains_key(&format!("{}__struct", n)) {
                    return Err(format!("native: struct '{}' has no single value (structs cannot be passed or returned yet)", n));
                }
                Err(format!("native: undefined {}", n))
            }
            Expr::Unary { op, rhs } => {
                let r = self.lower_expr(b, rhs, locals)?;
                match op {
                    UnOp::Neg => match r.ty {
                        LayoutTy::Scalar(ScalarTy::Int)   => Ok(Val::new(b.ins().ineg(r.v), r.ty)),
                        LayoutTy::Scalar(ScalarTy::Float) => Ok(Val::new(b.ins().fneg(r.v), r.ty)),
                        _ => Err("native: cannot negate".into()),
                    },
                    UnOp::Not => Ok(Val::new(b.ins().bxor_imm(r.v, 1), LayoutTy::Scalar(ScalarTy::Bool))),
                    UnOp::Deref => Err("native: deref is not supported (it needs a borrow representation; use the interpreter for &x / *p)".into()),
                }
            }
            Expr::Binary { op, lhs, rhs } => {
                let a = self.lower_expr(b, lhs, locals)?;
                let bv = self.lower_expr(b, rhs, locals)?;
                // String equality compares contents via the runtime helper.
                if matches!(a.ty, LayoutTy::Str) {
                    return match op {
                        BinOp::Eq | BinOp::Ne => {
                            let alen = a.len.ok_or("native: string comparison needs a string with a known length")?;
                            let blen = bv.len.ok_or("native: string comparison needs a string with a known length")?;
                            let ext = self.declare_ext("rept_str_eq", &[types::I64, types::I64, types::I64, types::I64], &[types::I8]);
                            let f = self.module().declare_func_in_func(ext, b.func);
                            let call = b.ins().call(f, &[a.v, alen, bv.v, blen]);
                            let eq = b.inst_results(call)[0];
                            let v = if matches!(op, BinOp::Eq) { eq } else { b.ins().bxor_imm(eq, 1) };
                            Ok(Val::new(v, LayoutTy::Scalar(ScalarTy::Bool)))
                        }
                        _ => Err(format!("native: unsupported {:?} on Str", op)),
                    };
                }
                let v = match (op, a.ty) {
                    (BinOp::Add, LayoutTy::Scalar(ScalarTy::Int))   => b.ins().iadd(a.v, bv.v),
                    (BinOp::Sub, LayoutTy::Scalar(ScalarTy::Int))   => b.ins().isub(a.v, bv.v),
                    (BinOp::Mul, LayoutTy::Scalar(ScalarTy::Int))   => b.ins().imul(a.v, bv.v),
                    (BinOp::Div, LayoutTy::Scalar(ScalarTy::Int))   => b.ins().sdiv(a.v, bv.v),
                    (BinOp::Add, LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fadd(a.v, bv.v),
                    (BinOp::Sub, LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fsub(a.v, bv.v),
                    (BinOp::Mul, LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fmul(a.v, bv.v),
                    (BinOp::Div, LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fdiv(a.v, bv.v),
                    (BinOp::Lt,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::SignedLessThan, a.v, bv.v),
                    (BinOp::Gt,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::SignedGreaterThan, a.v, bv.v),
                    (BinOp::Le,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::SignedLessThanOrEqual, a.v, bv.v),
                    (BinOp::Ge,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::SignedGreaterThanOrEqual, a.v, bv.v),
                    (BinOp::Eq,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::Equal, a.v, bv.v),
                    (BinOp::Ne,  LayoutTy::Scalar(ScalarTy::Int))   => b.ins().icmp(IntCC::NotEqual, a.v, bv.v),
                    (BinOp::Lt,  LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fcmp(FloatCC::LessThan, a.v, bv.v),
                    (BinOp::Gt,  LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fcmp(FloatCC::GreaterThan, a.v, bv.v),
                    (BinOp::Le,  LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fcmp(FloatCC::LessThanOrEqual, a.v, bv.v),
                    (BinOp::Ge,  LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fcmp(FloatCC::GreaterThanOrEqual, a.v, bv.v),
                    (BinOp::Eq,  LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fcmp(FloatCC::Equal, a.v, bv.v),
                    (BinOp::Ne,  LayoutTy::Scalar(ScalarTy::Float)) => b.ins().fcmp(FloatCC::NotEqual, a.v, bv.v),
                    (BinOp::Eq,  LayoutTy::Scalar(ScalarTy::Bool))  => b.ins().icmp(IntCC::Equal, a.v, bv.v),
                    (BinOp::Ne,  LayoutTy::Scalar(ScalarTy::Bool))  => b.ins().icmp(IntCC::NotEqual, a.v, bv.v),
                    (BinOp::And, LayoutTy::Scalar(ScalarTy::Bool))  => b.ins().band(a.v, bv.v),
                    (BinOp::Or,  LayoutTy::Scalar(ScalarTy::Bool))  => b.ins().bor(a.v, bv.v),
                    (op, t) => return Err(format!("native: unsupported {:?} on {:?}", op, t)),
                };
                let rt = match op {
                    BinOp::Lt | BinOp::Gt | BinOp::Le | BinOp::Ge
                    | BinOp::Eq | BinOp::Ne
                    | BinOp::And | BinOp::Or => LayoutTy::Scalar(ScalarTy::Bool),
                    _ => a.ty,
                };
                Ok(Val::new(v, rt))
            }
            Expr::Call { callee, args, .. } => {
                let Expr::Ident(fname) = &**callee else {
                    return Err("native: only direct calls are supported (method calls need struct-by-value passing)".into());
                };
                // Builtins first.
                match fname.as_str() {
                    "print" => {
                        if args.len() != 1 { return Err("print expects 1 arg".into()); }
                        // Struct values print field by field.
                        if let Expr::Ident(n) = &args[0] {
                            if let Some((_, LayoutTy::Struct(idx))) = locals.get(&format!("{}__struct", n)) {
                                return self.print_struct(b, n, *idx, locals);
                            }
                        }
                        let arg = self.lower_expr(b, &args[0], locals)?;
                        self.print_value(b, arg)?;
                        Ok(Val::unit(b.ins().iconst(types::I64, 0)))
                    }
                    "length" => {
                        if args.len() != 1 { return Err("length expects 1 arg".into()); }
                        let arg = self.lower_expr(b, &args[0], locals)?;
                        if !matches!(arg.ty, LayoutTy::Str) {
                            return Err("native: length only supports Str (lists are not supported yet)".into());
                        }
                        let len = arg.len.ok_or("native: length needs a string with a known length")?;
                        let ext = self.declare_ext("rept_str_len", &[types::I64, types::I64], &[types::I64]);
                        let f = self.module().declare_func_in_func(ext, b.func);
                        let call = b.ins().call(f, &[arg.v, len]);
                        let r = b.inst_results(call)[0];
                        Ok(Val::new(r, LayoutTy::Scalar(ScalarTy::Int)))
                    }
                    "str_concat" => {
                        if args.len() != 2 { return Err("str_concat expects 2 args".into()); }
                        let a = self.lower_expr(b, &args[0], locals)?;
                        let bv = self.lower_expr(b, &args[1], locals)?;
                        self.concat_vals(b, a, bv)
                    }
                    "int_to_str" => {
                        if args.len() != 1 { return Err("int_to_str expects 1 arg".into()); }
                        let arg = self.lower_expr(b, &args[0], locals)?;
                        self.int_to_str_val(b, arg)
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
                        Ok(Val::unit(b.ins().iconst(types::I64, 0)))
                    }
                    "alloc" => {
                        if args.len() != 1 { return Err("alloc expects 1 arg".into()); }
                        let arg = self.lower_expr(b, &args[0], locals)?;
                        let ext = self.declare_ext("rept_alloc", &[types::I64], &[types::I64]);
                        let f = self.module().declare_func_in_func(ext, b.func);
                        let call = b.ins().call(f, &[arg.v]);
                        let r = b.inst_results(call)[0];
                        Ok(Val::new(r, LayoutTy::Scalar(ScalarTy::Int)))
                    }
                    "free" => {
                        if args.len() != 1 { return Err("free expects 1 arg".into()); }
                        let arg = self.lower_expr(b, &args[0], locals)?;
                        let ext = self.declare_ext("rept_free", &[types::I64], &[]);
                        let f = self.module().declare_func_in_func(ext, b.func);
                        b.ins().call(f, &[arg.v]);
                        Ok(Val::unit(b.ins().iconst(types::I64, 0)))
                    }
                    _ => {
                        let info = self.funcs.get(fname.as_str()).cloned()
                            .ok_or_else(|| format!("native: unknown fn {}", fname))?;
                        if args.len() != info.params.len() {
                            return Err(format!("native: {} expects {} args, got {}", fname, info.params.len(), args.len()));
                        }
                        let mut vals = Vec::new();
                        for (a, pty) in args.iter().zip(info.params.iter()) {
                            let v = self.lower_expr(b, a, locals)?;
                            vals.push(v.v);
                            if matches!(pty, LayoutTy::Str) {
                                let len = v.len.ok_or_else(|| format!("native: cannot pass a string without a known length to {}", fname))?;
                                vals.push(len);
                            }
                        }
                        let fref = self.module().declare_func_in_func(info.id, b.func);
                        let call = b.ins().call(fref, &vals);
                        if matches!(info.ret, LayoutTy::Str) {
                            let ptr = b.inst_results(call)[0];
                            let len = b.inst_results(call)[1];
                            Ok(Val::str(ptr, len))
                        } else {
                            let result = b.inst_results(call)[0];
                            Ok(Val::new(result, info.ret))
                        }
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
                if let Some((v, t)) = locals.get(&key).cloned() {
                    let len = if matches!(t, LayoutTy::Str) {
                        locals.get(&format!("{}__len", key)).map(|(v, _)| *v)
                    } else { None };
                    return Ok(Val { v, ty: t, len });
                }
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
                    return Ok(Val::new(r, LayoutTy::Scalar(ScalarTy::Int)));
                }
                if let Some((_, LayoutTy::Struct(_))) = locals.get(root) {
                    return Err(format!("native: cannot access fields of struct parameter '{}' (struct parameters are not supported yet)", root));
                }
                Err(format!("native: unknown field {}", key))
            }
            Expr::ManualBlock { body } => {
                let mut local = locals.clone();
                self.lower_block(b, body, &mut local, LayoutTy::Unit)?;
                Ok(Val::unit(b.ins().iconst(types::I64, 0)))
            }
            Expr::ArenaBlock { .. } =>
                Err("native: arena blocks are not supported (they need the arena allocator and arena.alloc member calls)".into()),
            Expr::List(_) =>
                Err("native: lists are not supported (no heap collection type)".into()),
            Expr::Map(_) =>
                Err("native: maps are not supported (no heap collection type)".into()),
            Expr::Range { .. } =>
                Err("native: ranges are only supported as `for` iterators".into()),
            Expr::Index { .. } =>
                Err("native: indexing is not supported (lists are not supported yet)".into()),
            Expr::Send { .. } | Expr::Spawn { .. } | Expr::SpawnOn { .. } =>
                Err("native: agents and messaging are interpreted (no native agent runtime)".into()),
            Expr::FnLit { .. } =>
                Err("native: closures are not supported (no closure conversion)".into()),
            Expr::Borrow { .. } | Expr::Move { .. } | Expr::SharedOf { .. } =>
                Err("native: borrows, moves, and shared references are not supported (they need a borrow representation)".into()),
            Expr::Deref { .. } =>
                Err("native: deref is not supported (it needs a borrow representation; use the interpreter for &x / *p)".into()),
            Expr::Assign { .. } =>
                Err("native: assignment is only supported as a statement, not as a nested expression".into()),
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

    /// A string literal as a `Val` (address + byte length).
    fn str_lit_val(&mut self, b: &mut FunctionBuilder, s: &str) -> Result<Val, String> {
        if s.is_empty() {
            let ptr = b.ins().iconst(types::I64, 0);
            let len = b.ins().iconst(types::I64, 0);
            Ok(Val::str(ptr, len))
        } else {
            let ptr = self.str_literal_addr(b, s)?;
            let len = b.ins().iconst(types::I64, s.len() as i64);
            Ok(Val::str(ptr, len))
        }
    }

    /// Concatenate two string values via `rept_str_concat`.
    fn concat_vals(&mut self, b: &mut FunctionBuilder, a: Val, bv: Val) -> Result<Val, String> {
        if !matches!(a.ty, LayoutTy::Str) || !matches!(bv.ty, LayoutTy::Str) {
            return Err("native: str_concat expects Str arguments".into());
        }
        let alen = a.len.ok_or("native: str_concat needs strings with known lengths")?;
        let blen = bv.len.ok_or("native: str_concat needs strings with known lengths")?;
        let ext = self.declare_ext("rept_str_concat", &[types::I64, types::I64, types::I64, types::I64], &[types::I64, types::I64]);
        let f = self.module().declare_func_in_func(ext, b.func);
        let call = b.ins().call(f, &[a.v, alen, bv.v, blen]);
        let ptr = b.inst_results(call)[0];
        let len = b.inst_results(call)[1];
        Ok(Val::str(ptr, len))
    }

    /// Convert an Int value to a string via `rept_int_to_str`.
    fn int_to_str_val(&mut self, b: &mut FunctionBuilder, arg: Val) -> Result<Val, String> {
        if !matches!(arg.ty, LayoutTy::Scalar(ScalarTy::Int)) {
            return Err("native: int_to_str expects an Int".into());
        }
        let ext = self.declare_ext("rept_int_to_str", &[types::I64], &[types::I64, types::I64]);
        let f = self.module().declare_func_in_func(ext, b.func);
        let call = b.ins().call(f, &[arg.v]);
        let ptr = b.inst_results(call)[0];
        let len = b.inst_results(call)[1];
        Ok(Val::str(ptr, len))
    }

    /// Convert a Float value to a string via `rept_float_to_str`.
    fn float_to_str_val(&mut self, b: &mut FunctionBuilder, arg: Val) -> Result<Val, String> {
        if !matches!(arg.ty, LayoutTy::Scalar(ScalarTy::Float)) {
            return Err("native: float_to_str expects a Float".into());
        }
        let ext = self.declare_ext("rept_float_to_str", &[types::F64], &[types::I64, types::I64]);
        let f = self.module().declare_func_in_func(ext, b.func);
        let call = b.ins().call(f, &[arg.v]);
        let ptr = b.inst_results(call)[0];
        let len = b.inst_results(call)[1];
        Ok(Val::str(ptr, len))
    }

    /// Convert a Bool value to a string via `rept_bool_to_str`.
    fn bool_to_str_val(&mut self, b: &mut FunctionBuilder, arg: Val) -> Result<Val, String> {
        if !matches!(arg.ty, LayoutTy::Scalar(ScalarTy::Bool)) {
            return Err("native: bool_to_str expects a Bool".into());
        }
        let ext = self.declare_ext("rept_bool_to_str", &[types::I8], &[types::I64, types::I64]);
        let f = self.module().declare_func_in_func(ext, b.func);
        let call = b.ins().call(f, &[arg.v]);
        let ptr = b.inst_results(call)[0];
        let len = b.inst_results(call)[1];
        Ok(Val::str(ptr, len))
    }

    /// Emit a `print` call for an already-lowered value.
    fn print_value(&mut self, b: &mut FunctionBuilder, arg: Val) -> Result<(), String> {
        // Freestanding kernels have no stdout: print goes to the
        // COM1 serial console instead.
        let fs = self.freestanding;
        match arg.ty {
            LayoutTy::Scalar(ScalarTy::Int) => {
                let sym = if fs { "rept_serial_print_i64" } else { "rept_print_i64" };
                let ext = self.declare_ext(sym, &[types::I64], &[]);
                let f = self.module().declare_func_in_func(ext, b.func);
                b.ins().call(f, &[arg.v]);
                Ok(())
            }
            LayoutTy::Scalar(ScalarTy::Float) => {
                let sym = if fs { "rept_serial_print_f64" } else { "rept_print_f64" };
                let ext = self.declare_ext(sym, &[types::F64], &[]);
                let f = self.module().declare_func_in_func(ext, b.func);
                b.ins().call(f, &[arg.v]);
                Ok(())
            }
            LayoutTy::Scalar(ScalarTy::Bool) => {
                let sym = if fs { "rept_serial_print_bool" } else { "rept_print_bool" };
                let ext = self.declare_ext(sym, &[types::I8], &[]);
                let f = self.module().declare_func_in_func(ext, b.func);
                b.ins().call(f, &[arg.v]);
                Ok(())
            }
            LayoutTy::Str => {
                let len = arg.len.ok_or("print: string length unknown")?;
                let sym = if fs { "rept_serial_print_str" } else { "rept_print_str" };
                let ext = self.declare_ext(sym, &[types::I64, types::I64], &[]);
                let f = self.module().declare_func_in_func(ext, b.func);
                b.ins().call(f, &[arg.v, len]);
                Ok(())
            }
            LayoutTy::Unit => Err("print: cannot print a Unit value".into()),
            LayoutTy::Struct(_) => Err("print: struct values can only be printed by name".into()),
            LayoutTy::Ptr => Err("print: cannot print a raw pointer".into()),
        }
    }

    /// Print a struct local as `Name { field: value, ... }` in
    /// declaration order, on one line. The line is built with
    /// `str_concat` (plus the scalar-to-string helpers) and printed
    /// once, because each `print` call adds a newline. (The
    /// interpreter prints the Debug form with hash-map field order;
    /// the native form is deterministic.)
    fn print_struct(
        &mut self,
        b: &mut FunctionBuilder,
        name: &str,
        idx: usize,
        locals: &HashMap<String, (Value, LayoutTy)>,
    ) -> Result<Val, String> {
        let layout = self.layouts.structs.get(idx).cloned()
            .ok_or_else(|| format!("print: unknown struct layout {}", idx))?;
        let mut acc = self.str_lit_val(b, &format!("{} {{ ", layout.name))?;
        for (i, (fname, _)) in layout.fields.iter().enumerate() {
            if i > 0 {
                let sep = self.str_lit_val(b, ", ")?;
                acc = self.concat_vals(b, acc, sep)?;
            }
            let label = self.str_lit_val(b, &format!("{}: ", fname))?;
            acc = self.concat_vals(b, acc, label)?;
            let key = format!("{}.{}", name, fname);
            let (v, t) = locals.get(&key).cloned()
                .ok_or_else(|| format!("print: missing field {}", key))?;
            let len = if matches!(t, LayoutTy::Str) {
                locals.get(&format!("{}__len", key)).map(|(v, _)| *v)
            } else { None };
            let field = Val { v, ty: t, len };
            let piece = match t {
                LayoutTy::Str => field,
                LayoutTy::Scalar(ScalarTy::Int) => self.int_to_str_val(b, field)?,
                LayoutTy::Scalar(ScalarTy::Float) => self.float_to_str_val(b, field)?,
                LayoutTy::Scalar(ScalarTy::Bool) => self.bool_to_str_val(b, field)?,
                LayoutTy::Struct(_) => return Err("print: nested structs are not supported".into()),
                _ => return Err(format!("print: cannot print struct field '{}' of this type", fname)),
            };
            acc = self.concat_vals(b, acc, piece)?;
        }
        let close = self.str_lit_val(b, " }")?;
        acc = self.concat_vals(b, acc, close)?;
        self.print_value(b, acc)?;
        Ok(Val::unit(b.ins().iconst(types::I64, 0)))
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
        Some(TypeAnn::Nil)   => Ok(LayoutTy::Unit),
        Some(TypeAnn::Struct { name, .. }) if name == "MemoryMap" => Ok(LayoutTy::Ptr),
        Some(TypeAnn::Struct { name, .. }) => {
            layouts.lookup(name)
                .map(|s| LayoutTy::Struct(usize::MAX - s.size)) // mark by size
                .ok_or_else(|| format!("unknown struct {}", name))
        }
        other => Err(format!("unsupported type {:?} (native signatures support Int, Float, Bool, Str, and struct params only)", other)),
    }
}

#[allow(dead_code)]
fn _unused(s: ScalarTy) -> ScalarTy { let _ = ty_to_scalar; s }
