use std::path::Path;
use rept_fmt::printer::Printer;
use rept_lexer::Lexer;
use rept_parser::Parser;

pub fn fmt_file(path: &Path, write: bool) -> Result<(), String> {
    let src = std::fs::read_to_string(path).map_err(|e| e.to_string())?;
    let toks  = Lexer::new(src.as_str()).tokenize()?;
    let stmts = Parser::new(toks).parse_program()?;
    let formatted = Printer::new().format(&stmts);
    if write {
        std::fs::write(path, &formatted).map_err(|e| e.to_string())?;
    } else {
        print!("{}", formatted);
    }
    Ok(())
}