use std::path::PathBuf;

mod run;
mod repl;
mod check;
mod fmt;
mod lint;
mod build;
mod kernel;
mod serve;

fn main() {
    let mut args = std::env::args().skip(1);
    match args.next().as_deref() {
        Some("run") => {
            let mut jit = false;
            let mut connect: Option<String> = None;
            let mut path = None;
            let mut iter = args.peekable();
            while let Some(a) = iter.next() {
                if a == "--jit" { jit = true; }
                else if a == "--connect" { connect = iter.next(); }
                else { path = Some(PathBuf::from(a)); }
            }
            let path = path.expect("usage: rept run [--jit] [--connect addr] <file>");
            if let Err(e) = run::run_file(&path, jit, connect.as_deref()) {
                eprintln!("error: {e}");
                std::process::exit(1);
            }
        }
        Some("check") => {
            let mut strict = false;
            let mut path = None;
            for a in args {
                if a == "--strict" { strict = true; }
                else               { path = Some(PathBuf::from(a)); }
            }
            let path = path.expect("usage: rept check [--strict] <file>");
            if let Err(e) = check::check_file(&path, strict) {
                eprintln!("error: {e}");
                std::process::exit(1);
            }
        }
        Some("lint") => {
            let mut strict = false;
            let mut deny_warnings = false;
            let mut path = None;
            for a in args {
                if a == "--strict" { strict = true; }
                else if a == "--deny-warnings" { deny_warnings = true; }
                else { path = Some(PathBuf::from(a)); }
            }
            let path = path.expect("usage: rept lint [--strict] [--deny-warnings] <file>");
            if let Err(e) = lint::lint_file(&path, strict, deny_warnings) {
                eprintln!("error: {e}");
                std::process::exit(1);
            }
        }
        Some("fmt") => {
            let mut write = false;
            let mut path = None;
            for a in args {
                if a == "-w" || a == "--write" { write = true; }
                else                           { path = Some(PathBuf::from(a)); }
            }
            let path = path.expect("usage: rept fmt [-w] <file>");
            if let Err(e) = fmt::fmt_file(&path, write) {
                eprintln!("error: {e}");
                std::process::exit(1);
            }
        }
        Some("build") => {
            let mut path = None;
            let mut out = PathBuf::from("a.out");
            let mut os = false;
            let mut linker: Option<PathBuf> = None;
            let mut iter = args.peekable();
            while let Some(a) = iter.next() {
                if a == "-o" { out = PathBuf::from(iter.next().expect("-o needs a path")); }
                else if a == "--os" { os = true; }
                else if a == "-T" { linker = Some(PathBuf::from(iter.next().expect("-T needs a path"))); }
                else { path = Some(PathBuf::from(a)); }
            }
            let path = path.expect("usage: rept build [--os] [-T linker.ld] <file> -o <out>");
            if let Err(e) = build::build_file(&path, &out, os, linker.as_deref()) {
                eprintln!("error: {e}");
                std::process::exit(1);
            }
        }
        Some("kernel") => {
            let mut path = None;
            let mut out = PathBuf::from("kernel.elf");
            let mut linker: Option<PathBuf> = None;
            let mut iter = args.peekable();
            while let Some(a) = iter.next() {
                if a == "-o" { out = PathBuf::from(iter.next().expect("-o needs a path")); }
                else if a == "--linker" { linker = Some(PathBuf::from(iter.next().expect("--linker needs a path"))); }
                else { path = Some(PathBuf::from(a)); }
            }
            let path = path.expect("usage: rept kernel <file> -o kernel.elf [--linker linker.ld]");
            if let Err(e) = kernel::build_kernel(&path, &out, linker.as_deref()) {
                eprintln!("error: {e}");
                std::process::exit(1);
            }
        }
        Some("serve") => {
            let port: u16 = args.next()
                .expect("usage: rept serve <port>")
                .parse()
                .expect("port must be a number");
            if let Err(e) = serve::serve(port) {
                eprintln!("error: {e}");
                std::process::exit(1);
            }
        }
        Some("repl") => repl::start(),
        Some("lsp")  => { eprintln!("lsp: not yet implemented in v1.0"); }
        Some(other)  => { eprintln!("unknown subcommand: {other}"); std::process::exit(2); }
        None         => { eprintln!("usage: rept <run|check|lint|fmt|build|kernel|serve|repl|lsp> [...]"); std::process::exit(2); }
    }
}