# ADR 0002 — Agent Model over Threads

## Decision
Actor-style agents with mailboxes, no shared mutable state.

## Rationale
- Eliminates data races by construction.
- Maps naturally to a future distributed runtime.

## Consequences
Some parallel algorithms need restructuring.