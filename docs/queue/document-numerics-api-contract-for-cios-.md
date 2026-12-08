# Document Numerics Api Contract For Cios 

<!-- drafted by the CIOS dev queue (job #4812, model tier large); merged on green CI, reported -->
## Numerics API Contract for CIOS Engineering Applications

The numerics API supplies fixed interfaces for computation in CIOS engineering modules. All activity stays limited to paper and testnet settings with no mainnet access or live credentials permitted. Core routines cover fitness scoring, downside deviation, Calmar weighting, Monte Carlo runs, and regime detection using double precision values only.

Entry points accept validated arrays and scalars then return results plus status codes. Model selection follows the ordered chain of cios-model first, then gemini, groq, openrouter, and local fallback. Each call enforces range checks and produces deterministic output under identical inputs. Kernel modules expose these functions through stable symbols that remain unchanged across minor releases.

Documentation requires plain ASCII text and exact parameter descriptions. Implementations avoid external dependencies beyond the freestanding C11 environment. Verification uses isolated test vectors that confirm numerical stability without side effects on system state. This contract keeps every engineering application aligned with the same safety and precision rules.
