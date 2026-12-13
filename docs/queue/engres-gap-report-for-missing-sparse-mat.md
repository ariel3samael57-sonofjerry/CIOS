# Engres Gap Report For Missing Sparse Mat

<!-- drafted by the CIOS dev queue (job #9764, model tier large); merged on green CI, reported -->
## ENGRES: Gap report for missing sparse matrix support in Skynet

ENGRES dimensional checks in kernel/engres.c cover only basic scalar comparisons for paper fitness and regime detection. No sparse matrix representation exists in the kernel sources. Current evolve.c, fitness.c, and paper_evolve_fitness.c operate on dense arrays or simple vectors, which limits handling of high-dimensional, mostly-zero data sets during walk-forward or Monte Carlo runs.

The absence forces full-matrix allocations in memory_manager.c and heap.c even when most entries are zero. This raises peak RAM use on t3.micro instances and slows batch_status and claim operations. No test in the tree exercises sparse storage or multiplication, so coverage remains zero for that path.

A minimal addition of coordinate-list or compressed-sparse-row structures inside engres.c would allow the existing fitness functions to accept sparse inputs without altering call sites. Tests must be added that fail on the current binary and pass only after the structures and associated multiply routine are present. All work stays inside paper or testnet constraints; no mainnet artifacts or secrets are introduced. The change must keep total kernel size under the existing load guard and produce green CI output on the documented workflow.
