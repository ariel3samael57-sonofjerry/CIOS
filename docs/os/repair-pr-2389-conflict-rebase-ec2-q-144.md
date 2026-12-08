# Repair Pr 2389 Conflict Rebase Ec2 Q 144

<!-- drafted by the CIOS dev queue (job #3776, model tier large); merged on green CI, reported -->
## Design

The repair targets PR 2389 by rebasing branch ec2/q-1442-tgbot-td3-safety-example-generator-promo onto main while preserving only verified changes from kernel/agent_training_td3.c and related freestanding modules. The plan first identifies graft points through commit history inspection, then removes any inflated sections that exceed the minimal scope required for the TD3 safety example generator. Rebase proceeds only after confirming all prior CI results remain green on the target mainline. De-grafting occurs via selective cherry-pick of clean hunks followed by a fresh push to the remote tracking branch. Final landing requires a second CI pass on the updated tree before merge. This sequence keeps the kernel sources additive, avoids any overwrite of existing files such as kernel/claim.c or kernel/evolve.c, and ensures the resulting state matches the documented 0.99.0 baseline. All steps favor remote validation paths to reduce local divergence risk.
