use std::path::Path;
use std::process::Command;

use rept_lexer::Lexer;
use rept_native::emit::Compiler;
use rept_native::freestanding::FreestandingCompiler;
use rept_parser::Parser;

pub fn build_file(
    src: &Path,
    out: &Path,
    os: bool,
    linker: Option<&Path>,
) -> Result<(), String> {
    let source = std::fs::read_to_string(src).map_err(|e| e.to_string())?;
    let toks   = Lexer::new(source.as_str()).tokenize()?;
    let stmts  = Parser::new(toks).parse_program()?;

    if os {
        build_os(&stmts, out, linker)
    } else {
        build_host(&stmts, out)
    }
}

fn build_host(stmts: &[rept_ast::nodes::Stmt], out: &Path) -> Result<(), String> {
    let mut compiler = Compiler::new_object()?;
    let prog = compiler.compile_program(stmts)?;
    let obj = compiler.finalize()?;
    let obj_path = out.with_extension("o");
    std::fs::write(&obj_path, &obj).map_err(|e| e.to_string())?;

    let entry = &prog.entry_name;
    let main_c = format!(
        r#"
        #include <stdio.h>
        extern long {entry}(void);
        int main(void) {{ printf("%ld\n", {entry}()); return 0; }}
        "#,
    );
    let main_path = out.with_extension("c");
    std::fs::write(&main_path, main_c).map_err(|e| e.to_string())?;

    let status = Command::new("cc")
        .arg(&main_path).arg(&obj_path)
        .arg("-o").arg(out)
        .arg("-L").arg("target/release/build")
        .status()
        .map_err(|e| format!("cc failed: {}", e))?;
    if !status.success() { return Err("linker failed".into()); }
    println!("built: {}", out.display());
    Ok(())
}

fn build_os(stmts: &[rept_ast::nodes::Stmt], out: &Path, linker: Option<&Path>) -> Result<(), String> {
    let mut compiler = FreestandingCompiler::new()?;
    let entry = compiler.compile_program(stmts)?;
    let obj = compiler.finish()?;
    std::fs::write(out, &obj).map_err(|e| e.to_string())?;
    println!("built freestanding object: {} (entry: {})", out.display(), entry);
    match linker {
        Some(l) => println!("linker script: {}", l.display()),
        None    => println!("no linker script (pass -T to specify one)"),
    }
    println!("link with the freestanding runtime:");
    println!("  ld -T <linker.ld> boot.o {} libruntime_freestanding.a -o kernel.elf", out.display());
    Ok(())
}