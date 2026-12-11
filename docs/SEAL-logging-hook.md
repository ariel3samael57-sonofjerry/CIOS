## SEAL logging hook integration example

This document shows a minimal integration point for SEAL logging hooks inside the freestanding CIOS kernel. The hook is registered at init time and emits structured events on the serial console only. No secrets, no mainnet activity, and no external calls are performed. The implementation uses a single function pointer table that the kernel core invokes on log events. Tests must cover both success and failure paths before any merge. All changes remain additive and respect the t3.micro load guard.
