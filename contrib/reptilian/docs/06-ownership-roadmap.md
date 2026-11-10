# Ownership Roadmap

## v0.3 — LANDED
Borrows, move, shared, lexical-region checker.

## v0.4 — LANDED
Struct field places; NLL (approximate).

## v0.5 — LANDED
Per-branch NLL; `&mut` write-through; `*v = n`.

## v0.6 — LANDED
Region variables.

## v0.7 — LANDED
Manual memory blocks: `manual { ... }` with `alloc(n)` / `free(p)`.
Static leak checker; runtime heap tracker.

## v0.8 — PLANNED
Borrows returned from functions properly; manual memory interaction
with agent spawn.