# Write Design Doc For Dimensional Units I

<!-- drafted by the CIOS dev queue (job #2944, model tier large); merged on green CI, reported -->
## Design for Dimensional Units in Contract Types

This section outlines a plan to add dimensional unit tracking to numeric types used in contract handling within CIOS. The goal is improved rigor for calculations that involve physical or financial quantities. Research focuses on language features from existing numeric libraries that enforce unit consistency at compile time or through static analysis. Paper and testnet environments only are considered for all evaluation steps.

Core requirements include support for base units such as length, time, and currency along with derived combinations. Conversion rules must remain explicit and reversible. Error paths for mismatched units are to be defined without runtime overhead in the freestanding kernel setting. Integration points are limited to existing numeric routines in kernel sources that already manage job outcomes and fitness metrics.

Evaluation criteria emphasize minimal added code size and compatibility with current C11 sources. Test vectors will cover common contract scenarios using synthetic data only. Remote model chains are preferred for language research to reduce risk of incomplete local results. All changes stay additive and follow observed success patterns from prior test vector work.
