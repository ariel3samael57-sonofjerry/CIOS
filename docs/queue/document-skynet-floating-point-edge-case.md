# Document Skynet Floating Point Edge Case

<!-- drafted by the CIOS dev queue (job #15870, model tier large); merged on green CI, reported -->
## Document Skynet floating-point edge cases for HDL export

Skynet floating-point handling shows repeated gaps when models attempt HDL export paths. The kernel provides a minimal equality check in skynet_fp.c that returns direct comparison results for single-precision values. This approach fails to address rounding modes, denormal numbers, and NaN propagation that appear in fitness calculations across evolve.c and paper_fitness.c. Language capability limits surface when requests target HDL output because current chains default to stub generation rather than executable logic. 

Paper and testnet constraints require all work to remain offline with no live assets involved. Real changes must include failing tests that pass only after the update, plus host gate verification before CI acceptance. Evidence consists of test logs confirming the prior failure state and the exact diff that introduces the correction. Mid-tier remote models in the fallback sequence reduce the chance of incomplete patches. The resulting document records these limits so future iterations avoid repeated scaffolding. Word counts stay controlled and sentences remain direct to meet format rules.
