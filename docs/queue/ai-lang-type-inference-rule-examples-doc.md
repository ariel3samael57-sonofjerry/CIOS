# Ai Lang Type Inference Rule Examples Doc

<!-- drafted by the CIOS dev queue (job #13086, model tier large); merged on green CI, reported -->
## AI lang type inference rule examples doc

This document outlines type inference rules for the AI language specification slice in the CIOS kernel. Rules operate on expressions that combine numeric literals, string values, and function results within the freestanding C11 sources. Inference starts from the most specific literal or declared type and widens as needed during arithmetic or concatenation. Numeric results adopt the widest operand type present. String results require both sides to resolve to string before any operation proceeds. Mismatched types without explicit conversion produce an inference failure. All content stays limited to paper and testnet use with the cios-model and its fallback chain of gemini, groq, openrouter, and local. Acceptance depends on real logic placed in the target file, tests that fail before the change and pass after, plus host gate and CI reports showing green status supported by output logs and the applied diff.
