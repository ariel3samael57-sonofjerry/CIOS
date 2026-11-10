//! Freestanding (OS/kernel) backend.
//!
//! NOTE: The freestanding compiler is not implemented yet. The C runtime
//! lives in `csrc/freestanding.c`; this module currently only exists so
//! the crate compiles. `rept build --os` and `rept kernel` will return
//! an error until the backend is written.

use rept_ast::nodes::Stmt;

pub struct FreestandingCompiler;

impl FreestandingCompiler {
    pub fn new() -> Result<Self, String> {
        Err("freestanding backend is not implemented yet".into())
    }

    pub fn compile_program(&mut self, _stmts: &[Stmt]) -> Result<String, String> {
        Err("freestanding backend is not implemented yet".into())
    }

    pub fn finish(self) -> Result<Vec<u8>, String> {
        Err("freestanding backend is not implemented yet".into())
    }
}
