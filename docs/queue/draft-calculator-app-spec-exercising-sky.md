# Draft Calculator App Spec Exercising Sky

<!-- drafted by the CIOS dev queue (job #5394, model tier large); merged on green CI, reported -->
## Draft calculator app spec exercising Skynet units

This document outlines a minimal calculator application that exercises Skynet units within the CIOS kernel version 0.99.0. The app runs exclusively on paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live trading commands are permitted at any stage.

The implementation uses the cios-model with an explicit fallback chain of gemini followed by groq, then openrouter, and finally local execution. Required language features include static integer arithmetic, basic string parsing for operations, and direct calls to kernel console and heap routines. All numeric handling stays within freestanding C11 constraints without external libraries.

Development follows strict host gate and test verification before any merge. Changes remain additive only and must produce green CI results. The spec targets 120 to 300 words of plain factual text using ASCII punctuation and no fenced sections. Mid remote model paths receive priority over rushed local alternatives when prior outputs show repeated junk patterns. The calculator exercises callgraph export, journal logging, and simple eventfd sequences to validate Skynet unit integration.
