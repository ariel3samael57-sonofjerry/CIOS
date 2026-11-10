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

    let mut failed = false;
    for e in &types.errors  { eprintln!("type error:   {}", e); failed = true; }
    for e in &own.errors    { eprintln!("own error:    {}", e); failed = true; }
    for e in &manual.errors { eprintln!("manual error: {}", e); failed = true; }
    for e in &arena.errors  { eprintln!("arena error:  {}", e); failed = true; }
    for e in &tensor.errors { eprintln!("tensor error: {}", e); failed = true; }

    if strict && !types.is_strict_ok()         { eprintln!("strict: type coverage below 100%"); failed = true; }
    if strict && !types.errors.is_empty()      { eprintln!("strict: type errors present"); failed = true; }
    if strict && !own.errors.is_empty()        { eprintln!("strict: ownership errors present"); failed = true; }
    if strict && !manual.errors.is_empty()     { eprintln!("strict: manual-memory errors present"); failed = true; }
    if strict && !arena.errors.is_empty()      { eprintln!("strict: arena errors present"); failed = true; }
    if strict && !tensor.errors.is_empty()     { eprintln!("strict: tensor errors present"); failed = true; }

    if failed { Err("check failed".into()) } else { Ok(()) }
}