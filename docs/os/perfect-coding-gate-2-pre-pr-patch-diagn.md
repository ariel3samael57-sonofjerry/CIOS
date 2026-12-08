# Perfect Coding Gate 2 Pre Pr Patch Diagn

<!-- drafted by the CIOS dev queue (job #4991, model tier large); merged on green CI, reported -->
## Perfect-Coding Gate 2 Design

Perfect-coding gate 2 enforces pre-PR patch diagnostics followed by in-place correction. The process begins with automated checks that verify patch format, hunk counts, and applicability under git apply without three-way merges. Any detected mismatch triggers immediate regeneration of the minimal unified diff using exact context lines from the source tree. 

Diagnostics also scan for class junk-patch patterns and reject outputs that exceed token or line budgets. Corrections occur locally on the affected file before any remote push. Only after all checks pass does the gate mark the change ready-for-pr. This sequence reduces repeated failures by addressing root causes at the source rather than retrying identical submissions. The design favors mid-path verification steps that confirm CI status remains green throughout. Every accepted patch therefore meets size, format, and correctness criteria on first submission. The gate records outcomes to refine future diagnostics without altering existing kernel sources.
