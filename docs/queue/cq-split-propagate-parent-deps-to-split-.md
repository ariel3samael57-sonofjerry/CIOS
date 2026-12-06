# Cq Split Propagate Parent Deps To Split 

<!-- drafted by the CIOS dev queue (job #2157, model tier mid); merged on green CI, reported -->
## cq split: propagate parent deps to split children

On 2026-12-05 an issue surfaced in the continuous queue scheduler. Jobs 1879 through 1885 carried a dependency list containing only job 1878, which acted as the Borg gate. When these jobs were split the child jobs 1889 through 1895 were instantiated with empty dependency lists. Workers therefore began the repair chain before gate 1878 had cleared, allowing jobs 1879 to 1883 to merge pull requests 705 through 709 ahead of schedule. The correction requires that every split operation copy the parent dependency set to each child and form the union with any child-specific entries. A regression test is needed that creates a parent job dependent on X, performs the split, and verifies that every child lists X while ready_jobs continues to exclude the children until X finishes. Gate constraints must remain intact across splits so that ordering guarantees are preserved.
