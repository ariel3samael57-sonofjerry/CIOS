//! `rept kernel <file> -o kernel.elf`.
//!
//! Compiles a Reptilian program to a freestanding object, links it with
//! the freestanding runtime into a 64-bit ELF, then wraps that ELF in a
//! 32-bit multiboot image QEMU's `-kernel` loader accepts (see
//! `wrap_bootable`). Requires `ld`, `objcopy`, and `as` (GNU binutils)
//! on PATH.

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
    // target/{debug,release}/build/rept-native/<hash>/out/
    // as librept_runtime_freestanding.a.
    let rt = locate_runtime_archive()
        .ok_or("could not find librept_runtime_freestanding.a; did you build with cargo?")?;

    // Link the 64-bit kernel ELF (kept next to the output for
    // debugging with nm/readelf/objdump).
    let out64 = out.with_extension("64.elf");
    let status = Command::new("ld")
        .arg("-T").arg(&script)
        .arg(&obj_path)
        .arg(&rt)
        .arg("-o").arg(&out64)
        .arg("--gc-sections")
        .status()
        .map_err(|e| format!("ld failed: {}", e))?;
    if !status.success() { return Err("linker failed".into()); }
    println!("linked 64-bit kernel: {}", out64.display());

    wrap_bootable(&out64, out)?;
    println!("built kernel: {}", out.display());
    println!("boot it with:");
    println!("  qemu-system-x86_64 -kernel {} -serial stdio -display none", out.display());
    Ok(())
}

/// Wrap a 64-bit kernel ELF in a 32-bit multiboot image.
///
/// QEMU's `-kernel` multiboot loader only accepts 32-bit ELFs, so the
/// 64-bit kernel cannot be booted directly. Instead we flatten it to a
/// raw binary, embed it at 1 MiB in a 32-bit ELF (so the multiboot
/// header is at the start of the loaded image), and add a tiny stub
/// that jumps to the trampoline entry `_start` at blob + 12 (the
/// 12-byte multiboot header), preserving EAX (magic) and EBX
/// (multiboot info pointer) for the multiboot handoff. Requires
/// `objcopy` and `as` on PATH.
fn wrap_bootable(kernel64: &Path, out: &Path) -> Result<(), String> {
    let tmp = std::env::temp_dir().join(format!("rept-kernel-{}", std::process::id()));
    std::fs::create_dir_all(&tmp).map_err(|e| e.to_string())?;
    let result = wrap_bootable_inner(kernel64, out, &tmp);
    let _ = std::fs::remove_dir_all(&tmp);
    result
}

fn wrap_bootable_inner(kernel64: &Path, out: &Path, tmp: &Path) -> Result<(), String> {
    // 1. Flatten the 64-bit ELF to a raw binary (LOAD segments only;
    //    .bss is NOBITS and not included -- the trampoline clears its
    //    page tables and the C statics are explicitly initialized).
    let blob = tmp.join("kernel.bin");
    run(Command::new("objcopy").arg("-O").arg("binary").arg(kernel64).arg(&blob),
        "objcopy -O binary")?;

    // 2. Write the wrapper stub + linker script.
    let stub = tmp.join("wrap.S");
    std::fs::write(&stub, WRAP_STUB).map_err(|e| e.to_string())?;
    let script = tmp.join("wrap.ld");
    std::fs::write(&script, WRAP_LD).map_err(|e| e.to_string())?;

    // 3. Assemble (32-bit) and link the wrapper. The stub's `.incbin`
    //    resolves against the working directory, so run `as` in `tmp`.
    let stub_o = tmp.join("wrap.o");
    run(Command::new("as").arg("--32").arg("-o").arg(&stub_o).arg(&stub).current_dir(tmp),
        "as --32")?;
    run(Command::new("ld").arg("-m").arg("elf_i386").arg("-T").arg(&script)
            .arg(&stub_o).arg("-o").arg(out),
        "ld -m elf_i386")?;

    // 4. Sanity check: the multiboot magic must be in the first 8 KiB
    //    of the output (QEMU scans the first 8 KiB of the image).
    let bytes = std::fs::read(out).map_err(|e| e.to_string())?;
    let head = &bytes[..bytes.len().min(8192)];
    if head.windows(4).position(|w| w == [0x02, 0xb0, 0xad, 0x1b]).is_none() {
        return Err("wrapped kernel has no multiboot header in its first 8 KiB".into());
    }
    Ok(())
}

fn run(cmd: &mut Command, what: &str) -> Result<(), String> {
    let status = cmd.status()
        .map_err(|e| format!("{} failed to run: {} (is binutils installed?)", what, e))?;
    if !status.success() { return Err(format!("{} failed", what)); }
    Ok(())
}

/// 32-bit wrapper stub: embeds the kernel binary at 1 MiB and jumps to
/// `_start` at blob + 12 with a direct relative jump, so EAX (magic)
/// and EBX (multiboot info pointer) reach the trampoline untouched.
const WRAP_STUB: &str = r#"    .section .kernel_blob, "a"
    .globl kernel_blob_start
kernel_blob_start:
    .incbin "kernel.bin"

    .section .text, "ax"
    .code32
    .globl wrap_entry
    .set kernel_entry, kernel_blob_start + 12
wrap_entry:
    jmp kernel_entry
"#;

/// Wrapper linker script: kernel blob at 1 MiB, stub code after it.
/// ENTRY is the stub; the multiboot header inside the blob sits at the
/// start of the loaded image.
const WRAP_LD: &str = r#"ENTRY(wrap_entry)
SECTIONS
{
    . = 1M;
    .kernel_blob : { *(.kernel_blob) }
    . = ALIGN(4K);
    .text : { *(.text) }
}
"#;

fn locate_runtime_archive() -> Option<std::path::PathBuf> {
    // Search target/{debug,release}/build for the compiled archive.
    // Cargo lays build script output out as build/<crate>/<hash>/out/
    // (older cargo used build/<crate>-<hash>/out/). Several hash dirs
    // can exist, so take the newest archive by modification time.
    let mut best: Option<(std::time::SystemTime, std::path::PathBuf)> = None;
    let mut consider = |candidate: std::path::PathBuf| {
        let Ok(meta) = std::fs::metadata(&candidate) else { return };
        let Ok(mtime) = meta.modified() else { return };
        if best.as_ref().map(|(t, _)| mtime > *t).unwrap_or(true) {
            best = Some((mtime, candidate));
        }
    };
    for profile in ["debug", "release"] {
        let base = std::path::PathBuf::from("target").join(profile).join("build");
        if let Ok(hashes) = std::fs::read_dir(base.join("rept-native")) {
            for h in hashes.flatten() {
                consider(h.path().join("out").join("librept_runtime_freestanding.a"));
            }
        }
        if let Ok(entries) = std::fs::read_dir(&base) {
            for e in entries.flatten() {
                let name = e.file_name();
                if !name.to_string_lossy().starts_with("rept-native-") { continue; }
                consider(e.path().join("out").join("librept_runtime_freestanding.a"));
            }
        }
    }
    best.map(|(_, p)| p)
}
