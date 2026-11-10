# ADR 0001 — Bootstrap in Rust

## Context
We need a host language for the first interpreter.

## Decision
Rust.

## Rationale
- The ownership model mirrors Rust's; reusing concepts shortens feedback.
- Cargo workspace gives reproducible multi-crate builds.

## Consequences
Contributors must know Rust. Acceptable until self-hosting (v1.0).