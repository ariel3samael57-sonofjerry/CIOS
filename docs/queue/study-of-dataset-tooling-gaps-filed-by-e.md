# Study Of Dataset Tooling Gaps Filed By E

<!-- drafted by the CIOS dev queue (job #17508, model tier mid); merged on green CI, reported -->
## [requeue #8877] Study of dataset tooling gaps filed by ENGRES calculator app

The ENGRES dimensional check module in kernel/engres.c interfaces with dataset utilities to ingest tabular experiment streams. An audit of current kernel facilities identifies key tooling gaps in dataset processing under freestanding C11 constraints.

First, kernel/csv_reader.c and kernel/dataset_loader.c remain stubs without tokenizers or bounds-checked parsing for multidimensional vectors. The ENGRES calculator requires fixed-point dimensional verification across physical metrics, but the loader provides no schema validation against kernel/exp_schema.c. This forces reliant modules to consume untyped buffers directly from VFS.

Second, dataset ingestion lacks robust integration with memory management. Free frame consumption via kernel/pmm.c and allocations in kernel/heap.c are not monitored by kernel/memory_tracking.c during ingestion. A malformed input file can exhaust the static budget in kernel/audit26-1.c without triggering an orderly return or exception record in kernel/except.c.

Third, stream verification relies on weak parity checks. While kernel/update_sig.c implements CRC32 IEEE checks, kernel/supply_verify.c only stubs external artifact validation. As a result, dataset loading cannot verify input integrity before passing records to statistical routines such as kernel/batch_walkforward.c or kernel/backtest_walkforward.c.

Addressing these gaps requires complete parser logic in kernel/csv_reader.c, deterministic bounds verification against kernel/exp_schema.c, and direct error propagation to prevent kernel panics. All tooling must operate entirely in testnet and paper modes, avoiding mainnet deployments, unvetted network drivers, and unauthenticated live execution paths.
