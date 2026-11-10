use std::io::{self, Write};
use crate::run::run_source;

pub fn start() {
    println!("reptilian v0.7 — type .exit to quit");
    let mut buf = String::new();
    loop {
        print!(">> ");
        io::stdout().flush().ok();
        buf.clear();
        match io::stdin().read_line(&mut buf) {
            Ok(0) | Err(_) => break, // EOF (e.g. Ctrl-D) or read error
            Ok(_) => {}
        }
        let line = buf.trim();
        if line == ".exit" { break; }
        if line.is_empty() { continue; }
        match run_source(line, false, None) {
            Ok(()) => {}
            Err(e) => eprintln!("error: {e}"),
        }
    }
}