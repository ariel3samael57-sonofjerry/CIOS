pub mod lower;
pub mod emit;
pub mod layout;
pub mod freestanding;

use rept_ast::nodes::Stmt;
use emit::Compiler;

pub fn jit_run(stmts: &[Stmt]) -> Result<i64, String> {
    let mut compiler = Compiler::new_jit()?;
    let prog = compiler.compile_program(stmts)?;
    let id = compiler.funcs_lookup(&prog.entry_name)
        .ok_or_else(|| format!("entry {} not found", prog.entry_name))?;
    let ptr = compiler.finalized_ptr(id)?;
    type Fn0 = unsafe extern "C" fn() -> i64;
    let f: Fn0 = unsafe { std::mem::transmute(ptr) };
    Ok(unsafe { f() })
}

impl Compiler {
    pub(crate) fn funcs_lookup(&self, name: &str) -> Option<cranelift_module::FuncId> {
        self.funcs.get(name).map(|f| f.id)
    }

    pub(crate) fn finalized_ptr(&self, id: cranelift_module::FuncId) -> Result<*const u8, String> {
        match &self.backend {
            emit::Backend::Jit(m) => Ok(m.get_finalized_function(id)),
            _ => Err("finalized_ptr: not a JIT backend".into()),
        }
    }
}