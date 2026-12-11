# Gate2 Live Fix Design 2026 12 11

<!-- drafted by the CIOS dev queue (job #9256, model tier large); merged on green CI, reported -->
## Gate2 Live Fix Design

The Gate2 live fix addresses two bugs in the host path at /root/cios/queue/patch_gate.py. The first bug occurs during pytest invocation without PYTHONPATH set to the package root, causing import failures for contrib modules. The second bug stems from a dangling regex that matches indented definitions instead of restricting matches to top level only.

Prior work in 7918/PR 5477 and 7104/PR 4832 produced false done states because those changes never reached the live host path or enforced the required scope limits on dangling removal. Both patches passed local checks yet left the production gate exposed to the same failures.

Sibling job 9257 implements the correction through PYTHONPATH configuration at each package root, restriction of dangling logic to top level def and class removals only, allowance for test local mock removal, and synchronization of the canonical server/queue/patch_gate.py with the host copy.

Live path verification requires that run_gate2 accepts a valid test_core patch while rejecting a known bad dangling patch. Host file hash must equal the repository hash after each run. This procedure confirms the fix before any wider rollout and prevents recurrence of the earlier false done outcomes.
