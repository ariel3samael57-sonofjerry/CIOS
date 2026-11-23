//! Freestanding (OS/kernel) backend.
//!
//! Compiles a Reptilian program to a freestanding object file with the
//! Cranelift object backend, for `rept build --os` / `rept kernel`.
//! The entry point must be `fn kernel_main(mmap: MemoryMap) -> Int`
//! (or `fn kernel_main() -> Int`); the object is linked with the C
//! freestanding runtime (`csrc/freestanding.c`, built as
//! `libruntime_freestanding.a`) and a linker script to produce a
//! kernel ELF.
//!
//! Freestanding differences from the host backend (see `emit.rs`):
//!   - `print` routes to the COM1 serial console (`rept_serial_*`)
//!   - bare-metal builtins: `hlt()`, `cli()`, `sti()`, `serial_init()`
//!   - `MemoryMap` parameters are raw pointers; `usable_bytes` and
//!     `total_bytes` lower to `rept_mmap_*` helpers
//!   - string literals are emitted as static data objects
//!
//! Boot path: the C runtime carries a multiboot header and a 32-bit
//! to 64-bit trampoline (`csrc/boot.S`) plus a boot entry (`csrc/boot.c`)
//! that builds the MemoryMap from the multiboot memory map and calls
//! `kernel_main`. `rept kernel` wraps the 64-bit ELF in a 32-bit
//! multiboot image (see `rept-cli/src/kernel.rs`) because QEMU's
//! `-kernel` loader only accepts 32-bit ELFs. Verified 2026-11-23:
//! `examples/kernel_hello.rep` boots in QEMU and prints on COM1.

use rept_ast::nodes::Stmt;

use crate::emit::Compiler;

pub struct FreestandingCompiler {
    compiler: Compiler,
    entry: String,
}

impl FreestandingCompiler {
    pub fn new() -> Result<Self, String> {
        Ok(Self {
            compiler: Compiler::new_freestanding()?,
            entry: String::new(),
        })
    }

    /// Compile the program. The entry point must be `kernel_main`;
    /// returns its name on success.
    pub fn compile_program(&mut self, stmts: &[Stmt]) -> Result<String, String> {
        let prog = self.compiler.compile_program_as(stmts, "kernel_main")?;
        self.entry = prog.entry_name.clone();
        Ok(prog.entry_name)
    }

    /// Finish the object module and return the object file bytes.
    pub fn finish(self) -> Result<Vec<u8>, String> {
        self.compiler.finalize()
    }
}
