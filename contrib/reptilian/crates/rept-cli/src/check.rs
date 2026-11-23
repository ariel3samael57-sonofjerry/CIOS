use std::path::Path;

use rept_arena::check::ArenaChecker;
use rept_lexer::Lexer;
use rept_manual::check::ManualChecker;
use rept_own::check::BorrowChecker;
use rept_parser::Parser;
use rept_tensor::check::TensorChecker;
use rept_types::check::Checker;

pub fn check_file(path: &Path, strict: bool) -> Result<(), String> {
    let src = std::fs::read_to_string(path).map_err(|e| e.to_string())?;
    let toks  = Lexer::new(src.as_str()).tokenize()?;
    let stmts = Parser::new(toks).parse_program()?;

    let types = Checker::new().run(&stmts);
    println!("type coverage: {:.0}% ({}/{})",
             types.coverage() * 100.0, types.typed, types.total);
    for (name, ty) in &types.inferred_lets { println!("  let {}: {:?}", name, ty); }
    for (name, ty) in &types.inferred_fns  { println!("  fn {}: {:?}", name, ty); }

    let own = BorrowChecker::new().run(&stmts);
    println!("moves: {}, borrows: {}, ownership errors: {}",
             own.moves, own.borrows, own.errors.len());
    for (place, start, end) in &own.borrow_ends {
        if start != end { println!("borrow of {} ends at line {}", place, end); }
    }

    let manual = ManualChecker::new().run(&stmts);
    println!("manual allocs: {}, frees: {}, errors: {}",
             manual.allocs, manual.frees, manual.errors.len());

    let arena = ArenaChecker::new().run(&stmts);
    println!("arena allocs: {}, resets: {}, errors: {}",
             arena.allocs, arena.resets, arena.errors.len());

    let tensor = TensorChecker::new().run(&stmts);
    println!("tensor ops: {}, errors: {}",
             tensor.tensors_seen, tensor.errors.len());

    // Checker errors in the shared CIOS diagnostic shape
    // (see parity/DIAGNOSTICS.md). The checkers carry no source
    // positions, so the position-less `file: CODE: message` form is used.
    let mut failed = false;
    for e in &types.errors  { eprintln!("{}: REP2001: {}", path.display(), e); failed = true; }
    for e in &own.errors    { eprintln!("{}: REP2002: {}", path.display(), e); failed = true; }
    for e in &manual.errors { eprintln!("{}: REP2003: {}", path.display(), e); failed = true; }
    for e in &arena.errors  { eprintln!("{}: REP2004: {}", path.display(), e); failed = true; }
    for e in &tensor.errors { eprintln!("{}: REP2005: {}", path.display(), e); failed = true; }

    if strict && !types.is_strict_ok()         { eprintln!("{}: REP2010: strict: type coverage below 100%", path.display()); failed = true; }
    if strict && !types.errors.is_empty()      { eprintln!("{}: REP2010: strict: type errors present", path.display()); failed = true; }
    if strict && !own.errors.is_empty()        { eprintln!("{}: REP2010: strict: ownership errors present", path.display()); failed = true; }
    if strict && !manual.errors.is_empty()     { eprintln!("{}: REP2010: strict: manual-memory errors present", path.display()); failed = true; }
    if strict && !arena.errors.is_empty()      { eprintln!("{}: REP2010: strict: arena errors present", path.display()); failed = true; }
    if strict && !tensor.errors.is_empty()     { eprintln!("{}: REP2010: strict: tensor errors present", path.display()); failed = true; }

    if failed { Err("check failed".into()) } else { Ok(()) }
}