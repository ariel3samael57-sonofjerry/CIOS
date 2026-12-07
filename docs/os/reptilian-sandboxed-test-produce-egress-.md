# Reptilian Sandboxed Test Produce Egress 

<!-- drafted by the CIOS dev queue (job #3415, model tier large); merged on green CI, reported -->
## Design

The Reptilian sandboxed test isolates egress paths inside a controlled kernel instance to generate verifiable block proofs. Execution stays within the existing process and memory subsystems so that output sequences can be captured and compared without external interfaces. The design records each egress attempt, applies the block rule set, and produces a compact proof artifact that satisfies the hold condition on PR 2736.

All steps remain additive to the current test harness. New vectors are appended only after prior runs complete cleanly, preserving the documented success rate for test-vector jobs. The proof is emitted as a deterministic digest rather than raw logs, allowing the claim runner to evaluate release criteria directly. This keeps the workflow inside the established scheduler limits and avoids any modification to production drivers or filesystems.

The approach favors repeatable mid-tier verification over local shortcuts, ensuring the released proof meets the same standards applied to earlier milestones. Once accepted, the hold on the pull request is cleared and the change proceeds to the next integration stage.
