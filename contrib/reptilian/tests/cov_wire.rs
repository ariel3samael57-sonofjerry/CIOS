//! Coverage tests for the wire stack: wire_codec.rs (was 22/72),
//! wire_server.rs (0/78), wire_client.rs (0/58), transport.rs (0/19),
//! plus remote.rs and the agent reply paths they drive.
//!
//! The server test runs a real supervisor on a loopback port in a
//! background thread and talks to it with the real client.

use std::io::Write;
use std::net::{TcpListener, TcpStream};
use std::sync::mpsc::channel;
use std::sync::{Arc, Mutex};
use std::time::Duration;

use rept_runtime::agent::Message;
use rept_runtime::env::Env;
use rept_runtime::value::{
    AgentHandle, Closure, MemoryKind, MemoryMapValue, MemoryRegion, RefHandle, RemoteHandle,
    StructValue, Value,
};
use rept_runtime::wire_codec::{decode, encode};
use rept_runtime::{remote, wire_client, wire_server};
use rept_wire::message::{ClientMessage, ServerMessage};
use rept_wire::transport;
use serde_json::Value as Json;
use serde_json::json;

// ------------------------------------------------------------------ codec

#[test]
fn codec_roundtrips_all_serializable() {
    let cases: Vec<Value> = vec![
        Value::Int(-7),
        Value::Float(2.5),
        Value::Str("hi".into()),
        Value::Bool(true),
        Value::Nil,
        Value::List(vec![Value::Int(1), Value::Str("two".into())]),
        Value::Map(
            [("k".to_string(), Value::Int(3))]
                .into_iter()
                .collect(),
        ),
        Value::Struct(StructValue {
            name: "Point".into(),
            fields: [("x".to_string(), Value::Int(1))]
                .into_iter()
                .collect(),
        }),
        Value::Range { start: 1, end: 5, inclusive: true },
        Value::Range { start: 1, end: 5, inclusive: false },
    ];
    for v in cases {
        let j = encode(&v).unwrap();
        let back = decode(&j).unwrap();
        assert_eq!(format!("{v:?}"), format!("{back:?}"), "value: {v:?}");
    }
}

#[test]
fn codec_agent_becomes_remote_ref() {
    let (tx, _rx) = channel::<Message>();
    let h = AgentHandle {
        id: 7,
        name: "c".into(),
        tx: Arc::new(Mutex::new(tx)),
    };
    let j = encode(&Value::Agent(h)).unwrap();
    assert_eq!(j, json!({"AgentRef": "c:7"}));
    let back = decode(&j).unwrap();
    assert!(matches!(back, Value::Native(n) if n == "<remote-ref:c:7>"));
}

#[test]
fn codec_rejects_non_serializable() {
    let (tx, _rx) = channel::<Message>();
    let mut cases: Vec<Value> = vec![
        Value::Closure(Closure {
            name: None,
            params: vec![],
            ret: None,
            body: vec![],
            env: Env::new(),
            method_self_ty: None,
            generics: vec![],
        }),
        Value::Ref(RefHandle::Shared(Arc::new(Value::Int(1)))),
        Value::Ref(RefHandle::Mut(Arc::new(Mutex::new(Value::Int(1))))),
        Value::Borrowed(Box::new(Value::Int(1))),
        Value::Moved,
        Value::Native("x".into()),
        Value::Shared(Arc::new(Value::Int(1))),
        Value::ManualPtr(0x1000),
        Value::ArenaPtr(0x2000),
        Value::TensorValue(Arc::new(rept_tensor::tensor::Tensor::zeros(1, 1))),
        Value::MemoryMap(Arc::new(MemoryMapValue {
            entries: vec![MemoryRegion { base: 0, length: 4096, kind: MemoryKind::Usable }],
        })),
    ];
    // A nested non-serializable inside a List / Map / Struct also fails.
    cases.push(Value::List(vec![Value::Int(1), Value::Moved]));
    cases.push(Value::Map(
        [("k".to_string(), Value::Native("n".into()))]
            .into_iter()
            .collect(),
    ));
    cases.push(Value::Struct(StructValue {
        name: "S".into(),
        fields: [("f".to_string(), Value::Moved)].into_iter().collect(),
    }));
    // Agent handle is serializable, but a Remote handle is not.
    let _ = &tx;
    for v in cases {
        assert!(encode(&v).is_err(), "should reject: {v:?}");
    }
}

#[test]
fn codec_decode_errors() {
    // Not an object and not the "Nil" string.
    assert!(decode(&json!(42)).is_err());
    assert!(decode(&json!("Nope")).is_err());
    assert!(decode(&json!({"Nope": 1})).is_err());
    // Struct missing name / fields.
    assert!(decode(&json!({"Struct": {"fields": {}}})).is_err());
    assert!(decode(&json!({"Struct": {"name": "P"}})).is_err());
    // Range missing start / end.
    assert!(decode(&json!({"Range": {"end": 5}})).is_err());
    assert!(decode(&json!({"Range": {"start": 1}})).is_err());
    // List / Map with a bad element fail.
    assert!(decode(&json!({"List": [1]})).is_err());
    assert!(decode(&json!({"Map": {"k": 42}})).is_err());
    // "Nil" decodes, and each scalar shape decodes to its type.
    assert!(matches!(decode(&json!("Nil")).unwrap(), Value::Nil));
    assert!(matches!(decode(&json!({"Float": 1.5})).unwrap(), Value::Float(_)));
    assert!(matches!(decode(&json!({"Bool": true})).unwrap(), Value::Bool(true)));
}

// -------------------------------------------------------------- transport

#[test]
fn transport_frame_roundtrip() {
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let port = listener.local_addr().unwrap().port();
    let server = std::thread::spawn(move || {
        let (mut sock, _) = listener.accept().unwrap();
        let msg: ClientMessage = transport::recv(&mut sock).unwrap();
        assert!(matches!(msg, ClientMessage::Load { .. }));
        transport::send(&mut sock, &ServerMessage::Loaded).unwrap();
    });
    let mut sock = TcpStream::connect(("127.0.0.1", port)).unwrap();
    transport::send(&mut sock, &ClientMessage::Load { source: "fn main() {}".into() })
        .unwrap();
    let reply: ServerMessage = transport::recv(&mut sock).unwrap();
    assert!(matches!(reply, ServerMessage::Loaded));
    server.join().unwrap();
}

#[test]
fn transport_recv_rejects_bad_frames() {
    // Oversized length prefix.
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let port = listener.local_addr().unwrap().port();
    std::thread::spawn(move || {
        let (mut sock, _) = listener.accept().unwrap();
        sock.write_all(&0xFF00_0001u32.to_be_bytes()).unwrap();
        std::thread::sleep(Duration::from_millis(200));
    });
    let mut sock = TcpStream::connect(("127.0.0.1", port)).unwrap();
    let r: std::io::Result<ServerMessage> = transport::recv(&mut sock);
    assert!(r.is_err());

    // Well-sized frame with invalid JSON.
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let port = listener.local_addr().unwrap().port();
    std::thread::spawn(move || {
        let (mut sock, _) = listener.accept().unwrap();
        sock.write_all(&2u32.to_be_bytes()).unwrap();
        sock.write_all(b"no").unwrap();
    });
    let mut sock = TcpStream::connect(("127.0.0.1", port)).unwrap();
    let r: std::io::Result<ServerMessage> = transport::recv(&mut sock);
    assert!(r.is_err());
}

// ------------------------------------------------------- live server/client

const AGENT_SRC: &str = r#"
    agent Counter {
        state = 0
        on Inc(n) { state = state + n }
        on Get() { state }
    }
"#;

fn free_port() -> u16 {
    TcpListener::bind("127.0.0.1:0").unwrap().local_addr().unwrap().port()
}

fn start_server() -> u16 {
    let port = free_port();
    std::thread::spawn(move || {
        let _ = wire_server::run(port);
    });
    // Wait until the listener accepts connections.
    for _ in 0..50 {
        if TcpStream::connect(("127.0.0.1", port)).is_ok() {
            return port;
        }
        std::thread::sleep(Duration::from_millis(20));
    }
    panic!("server did not start on {port}");
}

#[test]
fn live_supervisor_roundtrip() {
    let port = start_server();
    let addr = format!("127.0.0.1:{port}");
    let client = wire_client::connect(&addr, AGENT_SRC).unwrap();
    remote::install(client.clone());
    assert!(remote::client().is_some());

    // A Remote handle is not serializable on the wire.
    let remote_val = Value::Remote(RemoteHandle {
        id: 1,
        name: "Counter".into(),
        client: client.clone(),
    });
    assert!(encode(&remote_val).is_err());
    assert_eq!(format!("{remote_val:?}"), "<remote Counter:1>");

    // Unknown agent fails to spawn; a known one spawns with id 1.
    assert!(client.spawn("Nope", AGENT_SRC).is_err());
    let id = client.spawn("Counter", AGENT_SRC).unwrap();
    assert_eq!(id, 1);

    // v0.6 client limitation, pinned: `spawn` dials a NEW connection
    // per call, while `invoke` sends over the `connect` connection, and
    // the server keeps agents per connection -- so an agent spawned via
    // the client can never be invoked via the client. The server answers
    // "no agent with id 1" (logged by the reader thread) and no reply
    // ever arrives.
    let rx = client.invoke(id, "Inc", vec![Value::Int(5)], true);
    assert!(rx.recv_timeout(Duration::from_secs(1)).is_err());

    // Invoke on an unknown agent id behaves the same way.
    let rx = client.invoke(9999, "Inc", vec![], true);
    assert!(rx.recv_timeout(Duration::from_secs(1)).is_err());

    // The full Load -> Spawn -> Invoke flow works end to end when all
    // messages share ONE connection (raw socket, same server).
    let mut sock = TcpStream::connect(&addr).unwrap();
    transport::send(&mut sock, &ClientMessage::Load { source: AGENT_SRC.into() }).unwrap();
    assert!(matches!(
        transport::recv::<ServerMessage>(&mut sock).unwrap(),
        ServerMessage::Loaded
    ));
    transport::send(&mut sock, &ClientMessage::Spawn { agent: "Counter".into(), as_id: 0 })
        .unwrap();
    let raw_id = match transport::recv::<ServerMessage>(&mut sock).unwrap() {
        ServerMessage::Spawned { agent_id } => agent_id,
        other => panic!("expected Spawned, got {other:?}"),
    };
    assert_eq!(raw_id, 1);
    let invoke = |sock: &mut TcpStream, id: u64, msg: &str, args: Vec<Json>| -> ServerMessage {
        transport::send(
            sock,
            &ClientMessage::Invoke { agent_id: id, msg: msg.into(), args, reply: true },
        )
        .unwrap();
        transport::recv::<ServerMessage>(sock).unwrap()
    };
    // Inc(5) mutates state and replies with the new value (assignment
    // expressions evaluate to the assigned value); Get() reads it back.
    // Args must be codec-encoded, not bare JSON: the server decodes each
    // arg with wire_codec, and a bare number decodes to Nil.
    let reply = invoke(&mut sock, raw_id, "Inc", vec![encode(&Value::Int(5)).unwrap()]);
    assert!(
        matches!(&reply, ServerMessage::Reply { value, .. } if matches!(decode(value).unwrap(), Value::Int(5))),
        "Inc reply: {reply:?}"
    );
    let reply = invoke(&mut sock, raw_id, "Get", vec![]);
    assert!(
        matches!(&reply, ServerMessage::Reply { value, .. } if matches!(decode(value).unwrap(), Value::Int(5))),
        "Get reply: {reply:?}"
    );
    // Unknown handler replies Nil (agent run_loop's no-handler branch).
    let reply = invoke(&mut sock, raw_id, "NoSuchMessage", vec![]);
    assert!(
        matches!(&reply, ServerMessage::Reply { value, .. } if matches!(decode(value).unwrap(), Value::Nil)),
        "unknown handler reply: {reply:?}"
    );
    // Invoke on an unknown agent id is a per-connection Error.
    let reply = invoke(&mut sock, 9999, "Inc", vec![]);
    assert!(
        matches!(&reply, ServerMessage::Error { message } if message.contains("no agent with id 9999")),
        "unknown id reply: {reply:?}"
    );
    // Fire-and-forget invoke (reply: false) gets no answer frame.
    transport::send(
        &mut sock,
        &ClientMessage::Invoke { agent_id: raw_id, msg: "Inc".into(), args: vec![encode(&Value::Int(1)).unwrap()], reply: false },
    )
    .unwrap();
    // The next frame we read is the Bye acknowledgement, not a reply.
    transport::send(&mut sock, &ClientMessage::Bye).unwrap();
    assert!(matches!(
        transport::recv::<ServerMessage>(&mut sock).unwrap(),
        ServerMessage::Loaded
    ));

    // An unserializable argument is answered with an encode-error string.
    let bad = Value::Closure(Closure {
        name: None,
        params: vec![],
        ret: None,
        body: vec![],
        env: Env::new(),
        method_self_ty: None,
        generics: vec![],
    });
    let rx = client.invoke(id, "Inc", vec![bad], true);
    let v = rx.recv_timeout(Duration::from_secs(5)).unwrap();
    assert!(
        matches!(v, Value::Str(ref s) if s.starts_with("encode error:")),
        "encode-error reply: {v:?}"
    );
}

#[test]
fn live_server_error_paths() {
    let port = start_server();
    let addr = format!("127.0.0.1:{port}");

    // Spawn before Load is a per-connection Error, not a disconnect.
    let mut sock = TcpStream::connect(&addr).unwrap();
    transport::send(&mut sock, &ClientMessage::Spawn { agent: "Counter".into(), as_id: 0 })
        .unwrap();
    let reply: ServerMessage = transport::recv(&mut sock).unwrap();
    match reply {
        ServerMessage::Error { message } => {
            assert!(message.contains("spawn before load"), "msg: {message}")
        }
        other => panic!("expected spawn-before-load error, got {other:?}"),
    }

    // Load, then Bye: the server answers Loaded and closes the session.
    transport::send(&mut sock, &ClientMessage::Load { source: AGENT_SRC.into() }).unwrap();
    let reply: ServerMessage = transport::recv(&mut sock).unwrap();
    assert!(matches!(reply, ServerMessage::Loaded));
    transport::send(&mut sock, &ClientMessage::Bye).unwrap();
    let reply: ServerMessage = transport::recv(&mut sock).unwrap();
    assert!(matches!(reply, ServerMessage::Loaded));

    // Load with unparseable source fails the connect handshake.
    assert!(wire_client::connect(&addr, "fn {{{").is_err());
    // Connect to a dead port fails.
    assert!(wire_client::connect("127.0.0.1:1", AGENT_SRC).is_err());
}
