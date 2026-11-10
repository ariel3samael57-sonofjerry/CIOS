//! `rept kernel <file> -o kernel.elf`.
//!
//! Compiles a Reptilian program to a freestanding object, links it with
//! the freestanding runtime, and produces a bootable ELF. Requires
//! `ld` (GNU linker) on PATH.

use std::path::Path;
use std::process::Command;

use rept_lexer::Lexer;
use rept_native::freestanding::FreestandingCompiler;
use rept_parser::Parser;

pub fn build_kernel(
    src: &Path,
    out: &Path,
    linker: Option<&Path>,
) -> Result<(), String> {
    let source = std::fs::read_to_string(src).map_err(|e| e.to_string())?;
    let toks   = Lexer::new(source.as_str()).tokenize()?;
    let stmts  = Parser::new(toks).parse_program()?;

    let mut compiler = FreestandingCompiler::new()?;
    let entry = compiler.compile_program(&stmts)?;
    let obj = compiler.finish()?;
    let obj_path = out.with_extension("o");
    std::fs::write(&obj_path, &obj).map_err(|e| e.to_string())?;
    println!("wrote object: {} (entry: {})", obj_path.display(), entry);

    // Find the linker script. If none given, look for a `.ld` next to
    // the source, then fall back to the default script in `rept-elf`.
    let script = match linker {
        Some(p) => p.to_path_buf(),
        None => {
            let auto = src.with_extension("ld");
            if auto.exists() { auto } else {
                return Err(
                    "no linker script: pass --linker <path> or place a .ld file next to the source"
                        .into());
            }
        }
    };

    // Find the freestanding runtime library. Cargo puts it under
    // target/release/build/rept-native-*/out/libruntime_freestanding.a
    let rt = locate_runtime_archive()
        .ok_or("could not find libruntime_freestanding.a; did you build with cargo?")?;

    let status = Command::new("ld")
        .arg("-T").arg(&script)
        .arg(&obj_path)
        .arg(&rt)
        .arg("-o").arg(out)
        .arg("--gc-sections")
        .status()
        .map_err(|e| format!("ld failed: {}", e))?;
    if !status.success() { return Err("linker failed".into()); }
    println!("built kernel: {}", out.display());
    println!("boot it with:");
    println!("  qemu-system-x86_64 -kernel {} -serial stdio -display none", out.display());
    Ok(())
}

fn locate_runtime_archive() -> Option<std::path::PathBuf> {
    // Search target/{debug,release}/build for the compiled archive.
    for profile in ["debug", "release"] {
        let base = std::path::PathBuf::from("target").join(profile).join("build");
        let Ok(entries) = std::fs::read_dir(&base) else { continue };
        for e in entries.flatten() {
            let name = e.file_name();
            if !name.to_string_lossy().starts_with("rept-native-") { continue; }
            let out = e.path().join("out");
            let candidate = out.join("libruntime_freestanding.a");
            if candidate.exists() { return Some(candidate); }
        }
    }
    None
}