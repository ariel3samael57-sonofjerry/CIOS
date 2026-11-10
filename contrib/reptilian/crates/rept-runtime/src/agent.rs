use std::sync::mpsc::{channel, Receiver, Sender};
use std::sync::{Arc, Mutex};
use std::thread;

use crate::env::Env;
use crate::eval::Evaluator;
use crate::registry::AgentSpec;
use crate::value::{AgentHandle, Value};
use rept_ast::nodes::Handler;

pub enum Message {
    Invoke { message: String, args: Vec<Value>, reply: Option<Sender<Value>> },
    Shutdown,
}

pub fn spawn_agent(id: u64, spec: AgentSpec, global: Env) -> AgentHandle {
    let (tx, rx) = channel::<Message>();
    let handle = AgentHandle {
        id,
        name: spec.name.clone(),
        tx: Arc::new(Mutex::new(tx)),
    };
    let handle_for_thread = handle.clone();

    thread::spawn(move || {
        let mut env = global.snapshot().child();
        for (name, init) in &spec.state {
            let v = Evaluator::eval_stmt(init, &mut env).unwrap_or(Value::Nil);
            env.define(name.clone(), v);
        }
        env.define("__self__".into(), Value::Agent(handle_for_thread));
        run_loop(rx, env, spec.handlers);
    });

    handle
}

fn run_loop(rx: Receiver<Message>, env: Env, handlers: Vec<Handler>) {
    while let Ok(msg) = rx.recv() {
        match msg {
            Message::Shutdown => break,
            Message::Invoke { message, args, reply } => {
                let Some(h) = handlers.iter().find(|h| h.message == message) else {
                    if let Some(tx) = reply { let _ = tx.send(Value::Nil); }
                    continue;
                };
                let mut scope = env.child();
                for (p, v) in h.params.iter().zip(args.into_iter()) {
                    scope.define(p.clone(), v);
                }
                let result = Evaluator::eval_block(&h.body, &mut scope).unwrap_or(Value::Nil);
                if let Some(tx) = reply { let _ = tx.send(result); }
            }
        }
    }
}