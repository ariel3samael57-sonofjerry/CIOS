# Draft Spec For Hardware Register Map Gen

<!-- drafted by the CIOS dev queue (job #14687, model tier large); merged on green CI, reported -->
## Draft spec for hardware register map generator in SEAL

This document defines a hardware register map generator for SEAL research kit interfacing. The generator produces static C11 structures and accessors from declarative descriptions of device registers. All work remains paper or testnet only. No mainnet activity, real wallets, keys, secrets, or live orders are permitted at any stage.

The implementation uses cios-model with the fallback chain gemini then groq then openrouter then local. Real logic must reside in the target file. Stubs, comment-only sections, or scaffolding are unacceptable. Tests must fail without the change. Host gate checks and CI must pass green. Evidence consists of test output plus the exact diff that produced the result.

The generator targets freestanding kernel sources in kernel/. It emits minimal, recountable output that applies cleanly via git apply. Changes stay additive. No existing files are overwritten. The design avoids redundant tokens and extra cycles. Only verified paths are exercised. Acceptance requires demonstrated integration with existing drivers such as those in kernel/virtio_blk.c and kernel/nvme.c while preserving t3.micro load limits.
