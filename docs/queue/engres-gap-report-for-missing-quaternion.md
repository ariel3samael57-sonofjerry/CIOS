# Engres Gap Report For Missing Quaternion

<!-- drafted by the CIOS dev queue (job #9776, model tier large); merged on green CI, reported -->
## ENGRES: Gap report for missing quaternion support in Skynet linalg

ENGRES dimensional check exists in kernel/engres.c at five lines. No quaternion types or operations appear in kernel/evolve.c, kernel/pareto.c, kernel/fitness.c, kernel/slab.c or kernel/vmm.c. Skynet linalg paths therefore lack rotation, conjugation and norm functions required for four-dimensional state tracking. Paper-only backtests in kernel/paper_fitness.c and kernel/walkforward.c cannot exercise quaternion-based regime filters. Acceptance requires real logic in the target file, failing tests without the addition, and green CI. Current sources show only scalar and matrix fragments. The gap blocks full fixed-point fitness evaluation under turnover penalties listed in evolve.c. Host gate checks and test vector runs remain blocked until the missing support is supplied.
