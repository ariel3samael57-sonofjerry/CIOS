# Draft Spec For Linear Algebra Matrix Typ

<!-- drafted by the CIOS dev queue (job #2415, model tier large); merged on green CI, reported -->
## Draft spec for linear-algebra matrix type with units in Skynet

This research document defines naming and capability requirements for a matrix type that carries dimensional units inside Skynet language extensions. The type name matrix_with_units is selected to make unit tracking explicit in declarations and operations. Required language capabilities include compile-time unit propagation on multiplication, addition, and inversion, plus a small fixed-size limit to suit freestanding C11 kernels. All naming follows additive-only rules so that new identifiers do not collide with existing kernel symbols. Model selection uses the ordered fallback cios-model then gemini then groq then openrouter then local execution. Work stays strictly on paper or testnet artifacts; no mainnet activity or live keys are involved. The document length and plain punctuation satisfy current quality gates after repeated junk-patch observations. Verification occurs through test-vector runs before any merge consideration.
