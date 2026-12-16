# Draft Spec For Units Aware Vector Type I

<!-- drafted by the CIOS dev queue (job #13242, model tier large); merged on green CI, reported -->
## Draft spec for units-aware vector type in SEAL

The units-aware vector type adds dimension tracking to SEAL language vectors used in CIOS simulation applications. Each element carries an explicit unit tag that the type system checks during arithmetic operations. Addition and multiplication succeed only when units align; otherwise the cios-cc compiler rejects the expression at build time. The feature targets kernel sources in kernel/ and integrates with evolve.c plus fitness modules for paper-only backtests. Real type-checking logic replaces any prior placeholders. Tests must fail before the edit and pass after, confirming the change supplies executable behavior rather than comments. Acceptance requires host gate approval plus full CI green status on the t3.micro guard. Evidence includes pre-change test logs showing unit mismatches and the exact unified diff that applies cleanly via git apply. All activity stays restricted to testnet or paper configurations with no external keys or live execution.
