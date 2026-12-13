# Draft Eda Netlist Exporter Design For Ai

<!-- drafted by the CIOS dev queue (job #9796, model tier large); merged on green CI, reported -->
## Draft EDA netlist exporter design for AI lang

This section outlines a minimal plan to add netlist export support for AI lang hardware interfacing research inside CIOS version 0.99.0. The work stays strictly on paper and testnet paths with no mainnet activity or live keys. Implementation will route through cios-model using the ordered fallback gemini then groq then openrouter then local. 

The exporter must contain real logic that produces valid netlist output rather than stubs or comments. New tests will be added so they fail on the prior tree and pass only after the change. All patches require host gate review plus green CI before merge. Evidence will consist of captured test output plus the exact unified diff that introduced the logic. 

Changes target kernel sources only when they directly support the exporter. The design favors the smallest complete solution that satisfies acceptance criteria. Remote model paths are used first to avoid local inference load. This approach reduces repeated failed attempts by requiring verified test results before any further edit.
