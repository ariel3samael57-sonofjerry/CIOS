//! Client-side distributed runtime. Provides a `RemoteHandle` that the
//! evaluator can use wherever an `AgentHandle` is used locally.

use std::collections::HashMap;
use std::io;
use std::net::TcpStream;
use std::sync::mpsc::{channel, Receiver, Sender};
use std::sync::{Arc, Mutex};

use crate::value::Value;
use serde_json::Value as Json;

use rept_wire::message::{ClientMessage, ServerMessage};
use rept_wire::transport;

pub struct RemoteConnection {
    pub id: u64,
    pub name: String,
    pub tx: Arc<Mutex<Sender<RemoteCommand>>>,
}

#[derive(Debug)]
pub enum RemoteCommand {
    Invoke { agent_id: u64, msg: String, args: Vec<Value>, reply: Option<Sender<Value>> },
    Bye,
}

/// Dial the supervisor at `addr`, upload `source`, and start a reader
/// thread that dispatches incoming replies.
pub fn connect(addr: &str, source: &str) -> io::Result<Arc<RemoteClient>> {
    let mut sock = TcpStream::connect(addr)?;
    transport::send(&mut sock, &ClientMessage::Load { source: source.into() })?;
    match transport::recv::<ServerMessage>(&mut sock)? {
        ServerMessage::Loaded => {}
        ServerMessage::Error { message } => {
            return Err(io::Error::new(io::ErrorKind::Other, message));
        }
        _ => return Err(io::Error::new(io::ErrorKind::InvalidData, "unexpected handshake")),
    }

    let (cmd_tx, cmd_rx) = channel::<RemoteCommand>();
    let pending: Arc<Mutex<HashMap<u64, Sender<Value>>>> = Arc::new(Mutex::new(HashMap::new()));

    // Writer thread: consumes commands, sends frames.
    let mut sock_for_writer = sock.try_clone()?;
    let pending_for_writer = pending.clone();
    let writer = std::thread::spawn(move || {
        while let Ok(cmd) = cmd_rx.recv() {
            match cmd {
                RemoteCommand::Bye => {
                    let _ = transport::send(&mut sock_for_writer, &ClientMessage::Bye);
                    break;
                }
                RemoteCommand::Invoke { agent_id, msg, args, reply } => {
                    let encoded: Result<Vec<Json>, _> = args.iter().map(crate::wire_codec::encode).collect();
                    let encoded = match encoded {
                        Ok(v) => v,
                        Err(e) => {
                            if let Some(tx) = reply { let _ = tx.send(Value::Str(format!("encode error: {}", e))); }
                            continue;
                        }
                    };
                    if let Some(tx) = &reply {
                        pending_for_writer.lock().unwrap().insert(agent_id, tx.clone());
                    }
                    let client_msg = ClientMessage::Invoke {
                        agent_id,
                        msg,
                        args: encoded,
                        reply: reply.is_some(),
                    };
                    if transport::send(&mut sock_for_writer, &client_msg).is_err() {
                        break;
                    }
                }
            }
        }
    });

    // Reader thread: dispatches replies to pending senders.
    let mut sock_for_reader = sock.try_clone()?;
    let pending_for_reader = pending.clone();
    std::thread::spawn(move || loop {
        match transport::recv::<ServerMessage>(&mut sock_for_reader) {
            Ok(ServerMessage::Reply { agent_id, value }) => {
                let v = crate::wire_codec::decode(&value).unwrap_or(Value::Nil);
                if let Some(tx) = pending_for_reader.lock().unwrap().remove(&agent_id) {
                    let _ = tx.send(v);
                }
            }
            Ok(ServerMessage::Error { message }) => {
                eprintln!("[wire] server error: {}", message);
            }
            Ok(_) => {}
            Err(_) => break,
        }
    });

    Ok(Arc::new(RemoteClient {
        addr: addr.into(),
        cmd_tx: Arc::new(Mutex::new(cmd_tx)),
        _writer: Mutex::new(Some(writer)),
    }))
}

pub struct RemoteClient {
    pub addr: String,
    cmd_tx: Arc<Mutex<Sender<RemoteCommand>>>,
    _writer: Mutex<Option<std::thread::JoinHandle<()>>>,
}

impl RemoteClient {
    /// Ask the server to spawn `agent` and return the numeric handle it
    /// assigns. v0.6 uses a single connection per client, so the id is
    /// scoped to this client session.
    pub fn spawn(&self, agent: &str, source: &str) -> io::Result<u64> {
        let mut sock = TcpStream::connect(&self.addr)?;
        transport::send(&mut sock, &ClientMessage::Load { source: source.into() })?;
        let _ = transport::recv::<ServerMessage>(&mut sock)?;
        transport::send(&mut sock, &ClientMessage::Spawn { agent: agent.into(), as_id: 0 })?;
        match transport::recv::<ServerMessage>(&mut sock)? {
            ServerMessage::Spawned { agent_id } => Ok(agent_id),
            ServerMessage::Error { message } => Err(io::Error::new(io::ErrorKind::Other, message)),
            _ => Err(io::Error::new(io::ErrorKind::InvalidData, "unexpected spawn reply")),
        }
    }

    pub fn invoke(&self, agent_id: u64, msg: &str, args: Vec<Value>, want_reply: bool) -> Receiver<Value> {
        let (tx, rx) = channel();
        let _ = self.cmd_tx.lock().unwrap().send(RemoteCommand::Invoke {
            agent_id,
            msg: msg.into(),
            args,
            reply: if want_reply { Some(tx) } else { None },
        });
        rx
    }
}