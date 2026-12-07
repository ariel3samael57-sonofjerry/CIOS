# Write Gap Report Template For Missing Li

<!-- drafted by the CIOS dev queue (job #3157, model tier large); merged on green CI, reported -->
## Gap Report Template for Missing Linalg Ops in SEAL

This template outlines a method to record absent linear algebra operations needed by SEAL for engineering closure mechanisms. It begins with the operation name and its required signature drawn from current kernel interfaces. Dependencies on modules such as heap allocation, floating point routines, and vector storage are listed next. Each gap entry states the impact on application correctness and the minimal extension path that preserves freestanding constraints. Validation steps reference only paper or testnet procedures with no external network or live execution. Model fallback order is recorded as cios-model first, followed by gemini, groq, openrouter, and local when needed. Reports stay within the 120 to 300 word range, use plain sentences, and avoid any fenced content. Completed templates are placed in the documentation queue for additive review only.
