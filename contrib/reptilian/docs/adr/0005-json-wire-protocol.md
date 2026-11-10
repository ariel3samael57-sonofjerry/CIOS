# ADR 0005 — JSON Wire Protocol

## Context
Options for cross-process encoding: bincode, MessagePack, Cap'n Proto,
JSON.

## Decision
JSON via serde_json, length-prefixed TCP frames.

## Rationale
- The wire must be debuggable with `nc` and `jq`.
- The value set is small enough that JSON overhead is fine.
- JSON has no schemas; the format evolves by adding keys.

## Consequences
- Adequate for RPC-shaped communication.
- Not suitable for high-throughput streaming (v0.7 will add binary).
- Struct values must be encodable as `name` + `fields`.