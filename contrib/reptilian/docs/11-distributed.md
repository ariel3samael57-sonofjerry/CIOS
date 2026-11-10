# Distributed Runtime (v0.6)

## The wire protocol

Every message between a client and a supervisor is a JSON object
inside a length-prefixed TCP frame: `[u32 BE length][JSON bytes]`.

**Client → Server:**

    {"kind": "Load", "source": "<entire source file>"}
    {"kind": "Spawn", "agent": "Counter", "as_id": 0}
    {"kind": "Invoke", "agent_id": 1, "msg": "Inc", "args": [{"Int": 5}], "reply": false}
    {"kind": "Bye"}

**Server → Client:**

    {"kind": "Loaded"}
    {"kind": "Spawned", "agent_id": 1}
    {"kind": "Reply", "agent_id": 1, "value": {"Int": 12}}
    {"kind": "Error", "message": "..."}

## Value encoding

    Int(x)    => {"Int": x}
    Float(x)  => {"Float": x}
    Str(s)    => {"Str": s}
    Bool(b)   => {"Bool": b}
    Nil       => "Nil"
    List(vs)  => {"List": [...]}
    Map(m)    => {"Map": {...}}
    Struct(s) => {"Struct": {"name": ..., "fields": {...}}}
    Agent(h)  => {"AgentRef": "<name>:<id>"}
    Range     => {"Range": {"start": ..., "end": ..., "inclusive": ...}}

Non-serializable: Closure, &ref, shared. Sending one is a runtime error.

## Supervisor

    rept serve 7070

- Binds 0.0.0.0:7070.
- Each connection is handled on its own OS thread.
- The client sends `Load` with its source; the supervisor re-parses
  the source and builds an agent registry.
- For each `Spawn`, the supervisor instantiates the agent locally and
  returns an integer id.
- `Invoke` sends the message to the agent's mailbox. If `reply: true`,
  the supervisor waits synchronously for the handler to return and
  sends the encoded value back.

## Client

    rept run --connect 127.0.0.1:7070 remote_counter.rep

- Uploads its source with `Load`.
- For each `spawn_on(...)`, sends `Spawn` and stores the returned id.
- `c ! Inc(5)` serializes `Inc` with `[{"Int": 5}]` and sends `Invoke`.
- `receive()` blocks on the client's INBOX, which the reader thread
  populates when a `Reply` frame arrives.

## Why source-upload

The supervisor re-parses the source the client sends. Benefits:

- No version skew between client and server binaries.
- Works with agents declared inline in scripts.
- Enables a single-file deployment story.

Costs:

- The supervisor runs untrusted code. v0.6 assumes a trusted network.
- Sandboxing is a v0.7 feature.

## What is *not* in v0.6

- Authentication. Any client can spawn any agent.
- Encryption. Traffic is plaintext TCP.
- Multiple supervisors. One connection = one supervisor.
- Load balancing across multiple supervisors.