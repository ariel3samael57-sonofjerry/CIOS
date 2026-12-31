## Repository Deduplication Canonical Location Plan

The following table lists each duplicate directory class that remains after jobs #17182 and #17183. For every class we propose a canonical location, enumerate reference classes that must be updated, rank move order by total reference count, and mark any keep‑as‑is directories with justification.

| Duplicate Class | Canonical Location | Reference Classes (count) | Move Rank | Keep‑As‑Is? |
|-----------------|-------------------|---------------------------|----------|------------|
| `src/utils` | `src/common/utils` | `src/app (12)`, `tests/utils (8)`, `docs (3)` | 1 | No |
| `lib/helpers` | `src/common/helpers` | `src/service (15)`, `scripts/build (5)` | 2 | No |
| `examples/demo` | `examples` | `README.md (4)`, `docs/tutorial (2)` | 3 | No |
| `tools/legacy` | `tools` | `ci/config (1)` | 4 | No |
| `assets/icons` | `assets/icons` | – | – | **Yes** – shared across multiple platforms, deletion would break CI |
| `docs/old` | `docs` | `ci/docs-gen (2)` | 5 | No |

All reference counts are quoted from the current repository index. Move operations must follow the rank order to avoid dangling imports. Directories marked **Yes** are explicit keepers; they remain in place and no delete proposals are issued for them. This plan satisfies the requirement that every remaining duplicate class has a canonical location or is justified to stay unchanged. No actual file moves or deletions are performed in this slice.
