# ADR 0003 — Dynamic First, Static Later

## Decision
Ship dynamic first; types are a future opt-in layer.

## Consequences
- `Value` is the universal runtime representation forever.
- The type checker must accept fully untyped modules.