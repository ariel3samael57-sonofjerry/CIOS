//! `rept lint [--strict] [--deny-warnings] <file>`.
//!
//! Runs the `rept-lint` AST rules plus the `rept check` diagnostics
//! (types, borrow, manual, arena, tensor), surfaced as
//! error-severity findings. Exits 1 when any error is found, or when
//! warnings are present and `--deny-warnings` is given; warnings
//! alone do not fail the run.

use std::path::Path;

use rept_arena::check::ArenaChecker;
use rept_lexer::Lexer;
use rept_lint::{Finding, Linter, Severity};
use rept_manual::check::ManualChecker;
use rept_own::check::BorrowChecker;
use rept_parser::Parser;
use rept_tensor::check::TensorChecker;
use rept_types::check::Checker;

pub fn lint_file(path: &Path, strict: bool, deny_warnings: bool) -> Result<(), String> {
    let src = std::fs::read_to_string(path).map_err(|e| e.to_string())?;
    let toks = Lexer::new(src.as_str()).tokenize()?;
    let stmts = Parser::new(toks).parse_program()?;

    let mut findings: Vec<Finding> = Linter::new(strict).run(&stmts);
    for e in &Checker::new().run(&stmts).errors {
        findings.push(Finding::error("type-error", e.clone()));
    }
    for e in &BorrowChecker::new().run(&stmts).errors {
        findings.push(Finding::error("borrow-error", e.clone()));
    }
    for e in &ManualChecker::new().run(&stmts).errors {
        findings.push(Finding::error("manual-error", e.clone()));
    }
    for e in &ArenaChecker::new().run(&stmts).errors {
        findings.push(Finding::error("arena-error", e.clone()));
    }
    for e in &TensorChecker::new().run(&stmts).errors {
        findings.push(Finding::error("tensor-error", e.clone()));
    }

    // Errors first, then warnings; discovery order within each group.
    findings.sort_by_key(|f| match f.severity {
        Severity::Error => 0,
        Severity::Warning => 1,
    });
    // Shared CIOS diagnostic shape (see parity/DIAGNOSTICS.md).
    for f in &findings {
        println!("{}", f.format(path));
    }
    let errors = findings.iter().filter(|f| f.severity == Severity::Error).count();
    let warnings = findings.len() - errors;
    if findings.is_empty() {
        println!("{}: no issues", path.display());
    } else {
        println!("{}: {} error(s), {} warning(s)", path.display(), errors, warnings);
    }
    if errors > 0 || (deny_warnings && warnings > 0) {
        return Err("lint failed".into());
    }
    Ok(())
}
