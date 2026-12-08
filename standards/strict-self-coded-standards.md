## Strict Self-Coded Software Standards Pack v1.0
RULE-001: path/import/linkage diagnostics mandatory before any build step
RULE-002: no prose-as-code; all claims backed by executed-artifact evidence
RULE-003: duplicate-symbol ban enforced at link time with named diagnostic
RULE-004: error-handling and logging standards: every path must log rule id on failure
RULE-005: test requirements per change kind: seeded violations must fail CI
RULE-006: naming/format rules: snake_case for rules, ASCII only in docs
CI enforcement: extend existing gates; violations fail build citing rule id + fix
Toolchain: Reptilian/Borg/AI-lang compilers emit RULE-XXX errors natively
Conformance: seeded violation tests + clean pass required; existing gates subsumed
