# Concurrency Model

## Agents

An agent is the only unit of concurrency. There are no threads, no
coroutines, and no shared mutable state exposed to user code.

## Reply protocol

    on Get(reply) { reply.send(state); 0 }

Caller:

    let me = self()
    c ! Get(me)
    let answer = receive()

## Local vs remote (v0.6)

- `spawn Counter()` — local agent in the current process.
- `spawn_on("addr:port", Counter())` — remote agent. Requires
  `--connect addr:port` at startup.

## Wire protocol

Messages are JSON documents inside length-prefixed TCP frames.
See `docs/11-distributed.md` for the full spec.

Serializable values: Int, Float, Str, Bool, Nil, List, Map, Struct,
AgentRef, Range.

Non-serializable: Closures, &refs, shared handles.

## Guarantees

- No two agents can observe each other's state directly.
- Local messages deep-copy payloads (except Shared).
- Remote messages serialize to JSON.
- The sending side blocks until the frame is written to the socket.
- Replies route back over the same TCP connection.