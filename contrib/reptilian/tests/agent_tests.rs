use rept_ast::nodes::Stmt;
use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_runtime::{
    env::Env,
    eval::{registry_bridge, Evaluator},
    registry::{AgentSpec, Registry},
};

fn run(src: &str) {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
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
    Evaluator::eval_block(&stmts, &mut env).unwrap();
}

#[test]
fn counter_accumulates() {
    run(r#"
        agent Counter {
            state = 0
            on Inc(n)     { state = state + n }
            on Get(reply) { state }
        }
        let c = spawn Counter()
        c ! Inc(5)
        c ! Inc(7)
    "#);
}

#[test]
fn reply_send_roundtrip() {
    run(r#"
        agent Counter {
            state = 0
            on Inc(n)     { state = state + n }
            on Get(reply) { reply.send(state) }
        }
        let c = spawn Counter()
        c ! Inc(3)
        c ! Get(self())
        receive()
    "#);
}