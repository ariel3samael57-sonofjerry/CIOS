# Reptilian Self Upgrade Latest Model Impr

<!-- drafted by the CIOS dev queue (job #16650, model tier mid); merged on green CI, reported -->
## Design

The reptilian self-upgrade path centers on kernel/evolve.c as the core fitness engine for model iteration inside CIOS. Fixed-point calculations there adjust base scores by turnover penalties measured in milli-units, allowing incremental refinement without external dependencies. Integration with kernel/learn.c supplies the 165-line training loop that feeds updated parameters back into the same freestanding C11 sources. 

Kernel/shell.c at 1399 lines provides the command surface for triggering upgrades while kernel/cc.c supplies the 479-line compiler that rebuilds changed modules in place. All modifications remain additive and confined to kernel/ sources so that CI checks stay green and no secrets enter the tree. 

Test vectors from prior runs confirm that logic changes in evolve.c produce measurable fitness deltas only when the full call chain through learn.c and shell.c executes. Without the update path the vectors report unchanged scores, satisfying the requirement that tests fail in the absence of the real change. The design therefore keeps every token accountable to observable kernel behavior on the supported architectures.
