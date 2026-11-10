use std::path::Path;
use std::sync::Arc;

use rept_ast::nodes::{Expr, Stmt};
use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_runtime::{
    env::Env,
    eval::{registry_bridge, Evaluator},
    registry::{AgentSpec, Registry},
    value::Value,
};

pub fn run_file(path: &Path, jit: bool, connect: Option<&str>) -> Result<(), String> {
    let src = std::fs::read_to_string(path).map_err(|e| e.to_string())?;
    run_source(&src, jit, connect)
}

pub fn run_source(src: &str, jit: bool, connect: Option<&str>) -> Result<(), String> {
    let toks  = Lexer::new(src).tokenize()?;
    let stmts = Parser::new(toks).parse_program()?;

    if jit {
        match rept_native::jit_run(&stmts) {
            Ok(v)  => { println!("{}", v); return Ok(()); }
            Err(e) => {
                eprintln!("[jit] fell back to interpreter: {}", e);
            }
        }
    }

    let registry = Registry::new();
    for s in &stmts {
        if let Stmt::Agent { name, state, handlers } = s {
            registry.register(AgentSpec {
                name: name.clone(),
                state: state.iter()
                    .map(|(k, e)| (k.clone(), Stmt::Expr(e.clone())))
                    .collect(),
                handlers: handlers.clone(),
            });
        }
    }
    registry_bridge::set(registry);

    let mut env = Env::new();
    env.define("__source__".into(), Value::Str(src.to_string()));

    if let Some(addr) = connect {
        let client = rept_runtime::wire_client::connect(addr, src)
            .map_err(|e| format!("connect to {}: {}", addr, e))?;
        rept_runtime::remote::install(Arc::clone(&client));
    }

    let result = Evaluator::eval_block(&stmts, &mut env);

    // Entry-point semantics: after the top-level definitions run,
    // invoke `fn main` if the program defines one (as in Rust/C) —
    // unless the program already calls `main()` explicitly at the
    // top level, in which case that call is the entry point.
    let explicit_main_call = stmts.iter().any(|s| matches!(s,
        Stmt::Expr(Expr::Call { callee, .. }) if matches!(&**callee, Expr::Ident(n) if n == "main")));
    let has_main = stmts.iter().any(|s| matches!(s, Stmt::Fn { name, .. } if name == "main"));
    if result.is_ok() && has_main && !explicit_main_call {
        if let Some(v) = env.lookup("main") {
            Evaluator::call(v, vec![]).map(|_: Value| ())?;
        }
    }

    result.map(|_: Value| ())
}