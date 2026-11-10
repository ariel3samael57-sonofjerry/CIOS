//! Supervisor. `rept serve <port>` runs this. Each client connection
//! gets its own agent namespace.

use std::collections::HashMap;
use std::io;
use std::net::{TcpListener, TcpStream};

use rept_ast::nodes::Stmt;
use rept_lexer::Lexer;
use rept_parser::Parser;
use crate::{
    env::Env,
    eval::{registry_bridge, Evaluator},
    registry::{AgentSpec, Registry},
    value::Value,
};
use serde_json::Value as Json;

use rept_wire::message::{ClientMessage, ServerMessage};
use rept_wire::transport;

pub fn run(port: u16) -> io::Result<()> {
    let listener = TcpListener::bind(("0.0.0.0", port))?;
    println!("rept supervisor listening on 0.0.0.0:{}", port);
    for stream in listener.incoming() {
        match stream {
            Ok(sock) => {
                std::thread::spawn(move || {
                    if let Err(e) = handle_client(sock) {
                        eprintln!("[wire] client disconnected: {}", e);
                    }
                });
            }
            Err(e) => eprintln!("[wire] accept failed: {}", e),
        }
    }
    Ok(())
}

fn handle_client(mut sock: TcpStream) -> io::Result<()> {
    // State per connection: the source we've been told to load, the
    // registry of agent specs from that source, and the live agent
    // handles we've spawned on this session.
    let mut source = String::new();
    let mut registry = Registry::new();
    let mut handles: HashMap<u64, crate::value::AgentHandle> = HashMap::new();
    let mut next_id: u64 = 1;

    loop {
        let msg: ClientMessage = match transport::recv(&mut sock) {
            Ok(m) => m,
            Err(e) => return Err(e),
        };
        match msg {
            ClientMessage::Load { source: s } => {
                source = s;
                registry = build_registry(&source)?;
                registry_bridge::set(registry.clone());
                transport::send(&mut sock, &ServerMessage::Loaded)?;
            }
            ClientMessage::Spawn { agent, .. } => {
                if source.is_empty() {
                    transport::send(&mut sock, &ServerMessage::Error {
                        message: "spawn before load".into(),
                    })?;
                    continue;
                }
                let spec = match registry.get(&agent) {
                    Some(s) => s,
                    None => {
                        transport::send(&mut sock, &ServerMessage::Error {
                            message: format!("unknown agent: {}", agent),
                        })?;
                        continue;
                    }
                };
                let id = next_id;
                next_id += 1;
                let mut env = Env::new();
                // Agent spec's state initializers need to run against an
                // env that can see global functions from the source.
                run_globals(&source, &mut env);
                let handle = crate::agent::spawn_agent(id, spec, env);
                handles.insert(id, handle);
                transport::send(&mut sock, &ServerMessage::Spawned { agent_id: id })?;
            }
            ClientMessage::Invoke { agent_id, msg, args, reply } => {
                let Some(handle) = handles.get(&agent_id) else {
                    transport::send(&mut sock, &ServerMessage::Error {
                        message: format!("no agent with id {}", agent_id),
                    })?;
                    continue;
                };
                let decoded: Vec<Value> = args.iter()
                    .map(|j| crate::wire_codec::decode(j).unwrap_or(Value::Nil))
                    .collect();

                // For v0.6 the reply is always optional; if requested, we
                // wait synchronously and echo back.
                let (rtx, rrx) = std::sync::mpsc::channel::<Value>();
                let message = crate::agent::Message::Invoke {
                    message: msg,
                    args: decoded,
                    reply: if reply { Some(rtx) } else { None },
                };
                let _ = handle.tx.lock().unwrap().send(message);

                if reply {
                    let value = rrx.recv().unwrap_or(Value::Nil);
                    let json = crate::wire_codec::encode(&value)
                        .unwrap_or_else(|_| Json::String("Nil".into()));
                    transport::send(&mut sock, &ServerMessage::Reply { agent_id, value: json })?;
                }
            }
            ClientMessage::Bye => {
                transport::send(&mut sock, &ServerMessage::Loaded)?;
                break;
            }
        }
    }
    Ok(())
}

fn build_registry(source: &str) -> io::Result<Registry> {
    let toks = Lexer::new(source).tokenize()
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))?;
    let stmts = Parser::new(toks).parse_program()
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))?;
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
    Ok(registry)
}

fn run_globals(source: &str, env: &mut Env) {
    let Ok(toks) = Lexer::new(source).tokenize() else { return };
    let Ok(stmts) = Parser::new(toks).parse_program() else { return };
    for s in stmts {
        // Only run fn/struct declarations; agents are handled separately.
        if matches!(s, Stmt::Fn { .. } | Stmt::Struct { .. }) {
            let _ = Evaluator::eval_stmt(&s, env);
        }
    }
}