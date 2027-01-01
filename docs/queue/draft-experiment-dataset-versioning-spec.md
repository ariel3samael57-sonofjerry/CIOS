# Draft Experiment Dataset Versioning Spec

<!-- drafted by the CIOS dev queue (job #8069, model tier mid); merged on green CI, reported -->
## Draft experiment dataset versioning spec for ENGRES tooling  

The ENGRES research suite must treat every experimental dataset as an immutable artifact that can be reproduced across test-net runs. Each dataset is identified by a **semantic version string** `vMAJOR.MINOR.PATCH` stored in the file header and mirrored in the kernel-level metadata table `dataset_version`.  

* **MAJOR** increments when the data schema changes (e.g., column addition, type alteration).  
* **MINOR** increments for additive, backward-compatible updates such as new rows or supplemental columns that do not affect existing analyses.  
* **PATCH** increments for corrections to existing rows, re-ordering, or any change that does not alter the schema or add data.  

The version is recorded in three places: the dataset file, the on-disk index (`/var/cios/dataset_index`), and the commit-time log entry produced by `kernel/dataset_loader.c`. The loader validates that the in-memory version matches the on-disk header; a mismatch aborts loading and emits a kernel panic with a clear message.  

All ENGRES pipelines must request a specific version via the `load_dataset(version)` API; the default is the latest stable version. Automated CI tests compare the loaded version against the expected string, guaranteeing that any change to the dataset forces an explicit version bump and a corresponding test update. This policy eliminates silent data drift while keeping the test-net environment deterministic and auditable.
