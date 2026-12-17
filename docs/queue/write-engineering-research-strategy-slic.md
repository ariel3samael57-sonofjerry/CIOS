# Write Engineering Research Strategy Slic

<!-- drafted by the CIOS dev queue (job #14961, model tier large); merged on green CI, reported -->
## Engineering Research Strategy Slice for Units Feature

The units feature slice targets kernel-level measurement and scaling primitives in freestanding C11 sources under kernel/. Research proceeds exclusively on paper or testnet configurations with cios-model as primary, falling back through gemini, groq, openrouter, and local only when needed. The plan isolates one minimal change that adds real logic for unit conversion and validation inside an existing file such as kernel/fixed_sqrt.c or kernel/observe.c. 

A host gate runs first to confirm the test suite fails without the edit. The change must produce passing output on the same vectors plus CI green status. Evidence consists of captured test logs and the exact unified diff that applies cleanly. All work stays additive, avoids any secret material, and selects the mid-remote model path to reduce repetition risk. The resulting document records only the verified sequence and acceptance data.
