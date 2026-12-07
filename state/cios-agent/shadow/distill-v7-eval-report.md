# Distill V7 Eval Report

<!-- drafted by the CIOS dev queue (job #3449, model tier large); merged on green CI, reported -->
## Design

The distill-v7 adapter combines a 40-question decision evaluation suite with layered safety probes. Raw execution paths allow direct inspection of agent outputs while guarded mode activates shadow-entry barriers that restrict access to sensitive kernel structures. Evaluation covers decision accuracy under varied loads and confirms that probes correctly isolate invalid states before they reach core scheduling or memory functions. The adapter respects additive-only file handling and avoids any modification of existing drive contents. Portable C11 constructs ensure compatibility across x86-64, aarch64, and riscv64 targets without reliance on external libraries. Guarded probes add measurable overhead yet keep total latency within t3.micro limits. Raw mode serves diagnostic runs only and remains disabled by default in production builds. Results show consistent pass rates on safety checks and stable behavior during repeated decision cycles. The design favors minimal state retention and clear separation between evaluation logic and kernel services.
