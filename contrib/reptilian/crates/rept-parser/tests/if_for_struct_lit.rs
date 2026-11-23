// Regression tests: a bare identifier followed by `{` must not be
// misparsed as a struct literal. `if c { ... }`, `while c { ... }`
// and `for x in xs { ... }` all put an identifier directly before
// the body block; genuine struct literals (`Point { x: 1 }`) must
// keep parsing.
use rept_ast::nodes::{Expr, Stmt};
use rept_lexer::Lexer;
use rept_parser::Parser;

fn parse(src: &str) -> Result<Vec<Stmt>, String> {
    let toks = Lexer::new(src).tokenize()?;
    Parser::new(toks).parse_program()
}

#[test]
fn if_bare_ident_condition() {
    let stmts = parse("if c { x = 1; }").expect("if c { } should parse");
    assert_eq!(stmts.len(), 1);
    match &stmts[0] {
        Stmt::If { cond, then, els } => {
            assert!(matches!(cond, Expr::Ident(n) if n == "c"), "cond was {:?}", cond);
            assert_eq!(then.len(), 1);
            assert!(els.is_none());
        }
        other => panic!("expected Stmt::If, got {:?}", other),
    }
}

#[test]
fn for_bare_ident_iter() {
    let stmts = parse("for x in xs { y = x; }").expect("for x in xs { } should parse");
    assert_eq!(stmts.len(), 1);
    match &stmts[0] {
        Stmt::For { var, iter, body } => {
            assert_eq!(var, "x");
            assert!(matches!(iter, Expr::Ident(n) if n == "xs"), "iter was {:?}", iter);
            assert_eq!(body.len(), 1);
        }
        other => panic!("expected Stmt::For, got {:?}", other),
    }
}

#[test]
fn while_bare_ident_condition() {
    let stmts = parse("while c { x = 1; }").expect("while c { } should parse");
    assert_eq!(stmts.len(), 1);
    match &stmts[0] {
        Stmt::While { cond, body } => {
            assert!(matches!(cond, Expr::Ident(n) if n == "c"), "cond was {:?}", cond);
            assert_eq!(body.len(), 1);
        }
        other => panic!("expected Stmt::While, got {:?}", other),
    }
}

#[test]
fn if_complex_condition() {
    // Boolean combination of bare identifiers.
    let stmts = parse("if a and b or c { x = 1; }").expect("if a and b or c should parse");
    assert!(matches!(&stmts[0], Stmt::If { .. }));
    // Comparison plus an else branch.
    let stmts = parse("if x > 1 { y = 2; } else { y = 3; }").expect("if/else should parse");
    match &stmts[0] {
        Stmt::If { cond, then, els } => {
            assert!(matches!(cond, Expr::Binary { .. }), "cond was {:?}", cond);
            assert_eq!(then.len(), 1);
            assert_eq!(els.as_ref().map(|b| b.len()), Some(1));
        }
        other => panic!("expected Stmt::If, got {:?}", other),
    }
    // Member-access condition (worked before; must keep working).
    let stmts = parse("if p.ready { x = 1; }").expect("if p.ready should parse");
    match &stmts[0] {
        Stmt::If { cond, .. } => {
            assert!(matches!(cond, Expr::Member { .. }), "cond was {:?}", cond);
        }
        other => panic!("expected Stmt::If, got {:?}", other),
    }
}

#[test]
fn struct_literal_still_parses() {
    let stmts = parse("let p = Point { x: 1, y: 2 };").expect("struct literal should parse");
    assert_eq!(stmts.len(), 1);
    match &stmts[0] {
        Stmt::Let { name, value, .. } => {
            assert_eq!(name, "p");
            match value {
                Expr::StructLit { name, fields, .. } => {
                    assert_eq!(name, "Point");
                    assert_eq!(fields.len(), 2);
                    assert_eq!(fields[0].0, "x");
                    assert_eq!(fields[1].0, "y");
                }
                other => panic!("expected StructLit, got {:?}", other),
            }
        }
        other => panic!("expected Stmt::Let, got {:?}", other),
    }
}

#[test]
fn empty_struct_literal_parses() {
    let stmts = parse("let e = Empty {};").expect("empty struct literal should parse");
    match &stmts[0] {
        Stmt::Let { value, .. } => {
            assert!(matches!(value, Expr::StructLit { fields, .. } if fields.is_empty()));
        }
        other => panic!("expected Stmt::Let, got {:?}", other),
    }
}

#[test]
fn struct_literal_in_condition_comparison() {
    // A genuine struct literal in condition position still works.
    let stmts = parse("if p == Point { x: 1 } { y = 2; }")
        .expect("struct literal in condition should parse");
    match &stmts[0] {
        Stmt::If { cond, then, .. } => {
            assert!(matches!(cond, Expr::Binary { .. }), "cond was {:?}", cond);
            assert_eq!(then.len(), 1);
        }
        other => panic!("expected Stmt::If, got {:?}", other),
    }
}

#[test]
fn nested_struct_literal_parses() {
    let stmts = parse("let p = Point { inner: Inner { x: 1 } };")
        .expect("nested struct literal should parse");
    match &stmts[0] {
        Stmt::Let { value, .. } => match value {
            Expr::StructLit { name, fields, .. } => {
                assert_eq!(name, "Point");
                assert_eq!(fields.len(), 1);
                assert!(matches!(&fields[0].1, Expr::StructLit { name, .. } if name == "Inner"));
            }
            other => panic!("expected StructLit, got {:?}", other),
        },
        other => panic!("expected Stmt::Let, got {:?}", other),
    }
}

#[test]
fn if_body_starting_with_struct_literal() {
    // The if body itself may start with a struct-literal statement;
    // the condition `c` must not swallow the block brace.
    let stmts = parse("if c { Point { x: 1 }; }").expect("if with struct-lit body should parse");
    match &stmts[0] {
        Stmt::If { cond, then, .. } => {
            assert!(matches!(cond, Expr::Ident(n) if n == "c"), "cond was {:?}", cond);
            assert_eq!(then.len(), 1);
            assert!(matches!(&then[0], Stmt::Expr(Expr::StructLit { .. })));
        }
        other => panic!("expected Stmt::If, got {:?}", other),
    }
}
