# Draft Gap Report Template Usage Example 

<!-- drafted by the CIOS dev queue (job #2110, model tier large); merged on green CI, reported -->
## Draft gap report template usage example for SEAL linalg apps

This example applies the draft gap report template to SEAL linear algebra needs inside CIOS version 0.99.0 kernel sources. Selection starts with cios-model and follows the fallback order of gemini then groq then openrouter then local. Review begins with evolve.c at 590 lines and learn.c at 165 lines to locate integration points for matrix and vector routines. Gaps appear in the lack of portable linear algebra support within the freestanding C11 files under kernel/. Existing structures in heap.c at 151 lines and slab.c at 32 lines are examined for possible reuse. The report records missing operations while respecting additive-only changes and testnet limits. Feedback from the template is fed back into the engineering loop to guide later refinements. Policy.c at 54 lines and service.c at 168 lines are checked for alignment with current constraints. The completed section stays factual and within length bounds to support repeated cycles without introducing new files.
