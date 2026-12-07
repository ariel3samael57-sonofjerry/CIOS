# Repair Pr 2045 Port Skynet Bytecode Veri

<!-- drafted by the CIOS dev queue (job #3254, model tier mid); merged on green CI, reported -->
## Design

Repair PR 2045 requires porting the Skynet bytecode verifier to integrate with the active kernel virtual machine implementation. The approach begins by examining existing bytecode paths in listed kernel sources such as kernel/evolve.c and kernel/learn.c. Changes remain additive only and avoid any deletion or overwrite of drive files. All modifications follow the rule that CI must stay green before any merge. The port targets minimal diffs that apply cleanly under git apply without three way merges on missing blobs. Architecture support stays limited to the documented freestanding C11 targets of x86 64 aarch64 and riscv64. Validation occurs first through the single successful test vectors job type before broader checks. Remote paths receive preference over local shortcuts to reduce repeated failures observed in prior junk patch attempts. The resulting document stays within strict word limits and uses only plain ASCII punctuation. This plan records the design decisions without introducing new file names beyond the source tree facts.
