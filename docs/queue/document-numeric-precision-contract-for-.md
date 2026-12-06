# Document Numeric Precision Contract For 

<!-- drafted by the CIOS dev queue (job #2863, model tier large); merged on green CI, reported -->
## Document numeric precision contract for Skynet kernel

The Skynet kernel component manages numeric computations that support ENGRES work inside the CIOS freestanding C11 environment. All activity stays limited to paper or testnet contexts with no mainnet exposure permitted. Double precision arithmetic follows the rules of the C11 standard present in kernel sources that contain floating point usage. Fitness, risk, and monte carlo modules apply fixed rounding and bounded iteration counts to prevent accumulation of errors across repeated runs. Model fallback proceeds through the ordered chain of gemini, groq, openrouter, and local execution to keep evaluation consistent. Buffer and array sizes for numeric data respect the limits of the heap, slab, and memory tracking structures already present. Results record in plain decimal form without hidden casts. This contract ensures reproducible outcomes on every supported architecture while preserving the additive nature of all drive updates and the green CI requirement before any merge.
