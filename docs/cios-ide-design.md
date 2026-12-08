## CIOS IDE Design

Editor core uses lightweight terminal UI with file open, syntax highlight for Reptilian, Borg, AI-lang via rule-based lexer. Diagnostics pull from strict standards pack, shown inline with rule IDs and one-click fixes. Build/test/run hooks call sandbox harness directly. Queue/PR panel runs pre-submit gate checks before job enqueue. Project browser lists files read-only. Settings toggle user vs designer/coder modes without exposing keys or wallets.

First build opens .reptilian files, applies highlight colors, surfaces live diagnostics on parse, executes sandbox test, and submits gated job. All paths stay in freestanding C11, no libc, under t3.micro limits. Evidence captured via build log and terminal output. No mainnet surfaces. Changes additive only. CI green required before any merge.
