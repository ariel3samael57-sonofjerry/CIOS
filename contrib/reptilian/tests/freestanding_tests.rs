//! Freestanding backend tests: `rept build --os` / `rept kernel` compile
//! real kernel programs to object files instead of erroring.

use rept_ast::nodes::Stmt;
use rept_lexer::Lexer;
use rept_native::emit::Compiler;
use rept_native::freestanding::FreestandingCompiler;
use rept_parser::Parser;

fn parse(src: &str) -> Vec<Stmt> {
    let toks = Lexer::new(src).tokenize().unwrap();
    Parser::new(toks).parse_program().unwrap()
}

fn compile_os(src: &str) -> Result<(String, Vec<u8>), String> {
    let stmts = parse(src);
    let mut c = FreestandingCompiler::new()?;
    let entry = c.compile_program(&stmts)?;
    Ok((entry, c.finish()?))
}

fn contains(bytes: &[u8], needle: &str) -> bool {
    bytes.windows(needle.len()).any(|w| w == needle.as_bytes())
}

#[test]
fn freestanding_compiler_constructs() {
    // Regression test: this used to unconditionally return
    // "freestanding backend is not implemented yet".
    assert!(FreestandingCompiler::new().is_ok());
}

#[test]
fn compiles_kernel_hello_example() {
    let src = include_str!("../examples/kernel_hello.rep");
    let (entry, obj) = compile_os(src).unwrap();
    assert_eq!(entry, "kernel_main");
    assert!(!obj.is_empty());
    // ELF object: kernel_main symbol + the string literal as static data.
    assert!(contains(&obj, "kernel_main"));
    assert!(contains(&obj, "hello from reptilian"));
    // Serial print + hlt imports, not host print.
    assert!(contains(&obj, "rept_serial_print_str"));
    assert!(contains(&obj, "rept_serial_print_i64"));
    assert!(contains(&obj, "rept_hlt"));
    assert!(contains(&obj, "rept_mmap_usable_bytes"));
    assert!(!contains(&obj, "rept_print_i64"));
}

#[test]
fn compiles_bare_metal_hello_example() {
    let src = include_str!("../examples/bare_metal_hello.rep");
    let (entry, obj) = compile_os(src).unwrap();
    assert_eq!(entry, "kernel_main");
    assert!(contains(&obj, "kernel_main"));
    assert!(contains(&obj, "serial_print_init"));
    assert!(contains(&obj, "hello from reptilian"));
}

#[test]
fn entry_is_kernel_main_even_when_not_last() {
    let src = r#"
        fn kernel_main() -> Int { print("boot") 0 }
        fn helper(x: Int) -> Int { x + 1 }
    "#;
    let (entry, obj) = compile_os(src).unwrap();
    assert_eq!(entry, "kernel_main");
    assert!(contains(&obj, "helper"));
}

#[test]
fn mmap_total_bytes_compiles() {
    let src = r#"
        fn kernel_main(mmap: MemoryMap) -> Int {
            print(mmap.total_bytes)
            0
        }
    "#;
    let (entry, obj) = compile_os(src).unwrap();
    assert_eq!(entry, "kernel_main");
    assert!(contains(&obj, "rept_mmap_total_bytes"));
}

#[test]
fn mmap_entries_is_a_clear_error() {
    let src = r#"
        fn kernel_main(mmap: MemoryMap) -> Int {
            print(mmap.entries)
            0
        }
    "#;
    let err = compile_os(src).unwrap_err();
    assert!(err.contains("entries"), "unexpected error: {err}");
}

#[test]
fn missing_kernel_main_errors() {
    let src = "fn main() -> Int { 0 }";
    let err = compile_os(src).unwrap_err();
    assert!(err.contains("kernel_main"), "unexpected error: {err}");
}

#[test]
fn host_object_supports_string_literals() {
    // The shared emitter now emits string literals as static data,
    // so host builds can print them too.
    let stmts = parse("fn main() -> Int { print(\"host hello\") 0 }");
    let mut c = Compiler::new_object().unwrap();
    let prog = c.compile_program(&stmts).unwrap();
    assert_eq!(prog.entry_name, "main");
    let obj = c.finalize().unwrap();
    assert!(contains(&obj, "host hello"));
    assert!(contains(&obj, "rept_print_str"));
}

#[test]
fn hlt_rejected_in_host_mode() {
    let stmts = parse("fn main() -> Int { hlt() 0 }");
    let mut c = Compiler::new_object().unwrap();
    let err = match c.compile_program(&stmts) {
        Ok(_) => panic!("expected hlt() to be rejected in host mode"),
        Err(e) => e,
    };
    assert!(err.contains("freestanding"), "unexpected error: {err}");
}

#[test]
fn freestanding_float_print_uses_serial() {
    let src = "fn kernel_main() -> Int { print(1.5) 0 }";
    let (_, obj) = compile_os(src).unwrap();
    assert!(contains(&obj, "rept_serial_print_f64"));
}
