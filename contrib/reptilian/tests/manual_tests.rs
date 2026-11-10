use rept_lexer::Lexer;
use rept_manual::check::ManualChecker;
use rept_parser::Parser;

fn check(src: &str) -> rept_manual::check::ManualReport {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    ManualChecker::new().run(&stmts)
}

#[test]
fn balanced_alloc_free_passes() {
    let r = check(r#"
        fn main() {
            manual {
                let p = alloc(64)
                free(p)
            }
        }
    "#);
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.allocs, 1);
    assert_eq!(r.frees, 1);
}

#[test]
fn leak_is_reported() {
    let r = check(r#"
        fn main() {
            manual {
                let p = alloc(64)
            }
        }
    "#);
    assert!(!r.errors.is_empty());
    assert!(r.errors.iter().any(|e| e.contains("leaked")));
}

#[test]
fn leak_in_if_branch_is_reported() {
    let r = check(r#"
        fn main() {
            manual {
                if true {
                    let p = alloc(64)
                }
            }
        }
    "#);
    assert!(r.errors.iter().any(|e| e.contains("leaked")));
}