# Gate2 live fix design — 2026-12-11

Status: landed. Host Gate2 fixed live 2026-12-11 under job #9251 and
canonicalized into the repo as `server/queue/patch_gate.py` by job #9257
(PR #7007). Host and repo copies are byte-identical:
sha256 `4b82dcfa39b63e109663220afcfa112a695040ebbdf11e87aebd4aff1fda8c43`.
The dead 3-line repo-root stub `patch_gate.py` (job #7104 / PR #4832) is
deleted. This document records the defects, the fixes, and the live
verification evidence. Line references are to the merged
`server/queue/patch_gate.py`.

## Background: why Dec 10 fixes were false-done

The Dec 10 chain check found three merged "fixes" that never reached
the live path:

- #7918 / PR #5477 added `scripts/gate2_harness.py` (8 lines) that the
  live Gate2 never invokes. Live Gate2 is
  `/root/cios/queue/patch_gate.py`, called from `worker.py`
  (`run_gate2`), and it kept failing Borg patches with
  `ModuleNotFoundError: borg`.
- #7919 / PR #5478 added placeholder `contrib/borg/mock_tangle.h` and
  `contrib/borg/other.c`; the Borg test blobs were unchanged and
  `MockTangle` remained in both test files.
- #7104 / PR #4832 added a 3-line dead stub at repo-root
  `patch_gate.py`; the host Gate2 had no mock-removal logic at all.

Jobs #6815, #6818, #6819, and #7103 were blocked
"needs-bigger-model" as a misdiagnosis: the failures were harness
bugs, not model limits. Job #9251 was queued to fix the live Gate2
itself, with live-path acceptance (known-good passes, known-bad
rejected, host/repo hash match).

## Defect 1: pytest ran without PYTHONPATH

Gate2 runs the tests a patch touches. The pytest invocation passed no
`PYTHONPATH`, so any test importing a package that lives under a
subdirectory root (for example `contrib/borg`, imported as `borg`)
failed at collection with `ModuleNotFoundError: borg`, regardless of
patch quality. Every Borg patch was unfixable by construction.

## Defect 2: dangling detection matched indented defs and common names

The dangling check finds symbols a diff removes or renames and flags
remaining references. Two scope errors made it false-positive:

- The removal regex allowed leading whitespace, so method definitions
  (indented `def`) counted as removed top-level symbols. Removing or
  renaming a class flagged `__init__` against every file in the repo
  that defines one.
- Reference search used whole-word grep across the repo, so common
  names (`sign`, `sensor_to_tangle`) in unrelated trees counted as
  references to the removed symbol.

A third, related error: import resolution only accepted modules
relative to the repo root, so valid package imports such as
`borg.iota.tangle` from `contrib/borg/tests/` were flagged
unresolved, and namespace packages (directories without
`__init__.py`) were not recognized at all.

## Fixes landed (job #9251, repo copy job #9257)

All references below are to `server/queue/patch_gate.py` as merged.

1. **PYTHONPATH per test file.** `_run` (line 34) accepts
   `env_extra`; `_pythonpath_for` (line 40) builds the path from the
   test file's ancestor directories plus the repo root plus any
   existing `PYTHONPATH`. The pytest invocation passes it, so
   `contrib/borg/tests/test_core.py` imports `borg` correctly.
2. **Top-level dangling scope.** The dangling section (line 319)
   considers only top-level `def`/`class` removals (no leading
   whitespace in the match), excludes dunder names, and derives
   `defined_now` from module-level AST nodes only. Renaming a class
   no longer flags `__init__`.
3. **Same-patch exclusion.** References from other files in the same
   patch do not count as dangling users (line 332): a two-file patch
   that removes a symbol and its uses together is clean. References
   inside the changed file itself still count.
4. **Import resolution from package roots.** `module_ok` (line 95)
   tries ancestor package roots of the importing file, so
   `borg.iota.tangle` resolves from `contrib/borg/tests/`. A
   directory holding `.py` files without `__init__.py` counts as a
   namespace package, so `from borg.iot import scheduler` resolves.
5. **Import-path symbol binding.** `_binds_symbol` (line 190), with
   `_imports_module` (line 163), decides whether a candidate user
   file actually binds to the removed symbol: an import of the
   symbol from the changed module, a bare-name use in the changed
   file or in a file importing its module, or attribute access
   through a module alias imported from that module. A file defining
   its own top-level symbol of the same name (for example
   `identity.sign` versus a removed test-local `sign`) does not
   bind, and neither does attribute access through an unrelated
   module.
6. **Package-root test selection.** `_tests_for` (line 349) selects
   tests from the module's own directory or a `tests/` directory
   under an ancestor package root. A same-basename test in an
   unrelated tree (for example `server/tests/test_scheduler.py` for
   a Borg scheduler patch) is no longer selected.

`run_gate2` (line 370) remains fail-closed: unfixable findings block
ready-for-pr exactly as before. None of the fixes weaken a check;
each narrows a check to the files and symbols it can actually bind.

## Live verification evidence (2026-12-11)

Run against the patched host Gate2 in scratch worktrees with git
hooks disabled (`git -c core.hooksPath=/dev/null`):

- **A2 known-good:** a clean `test_devices.py` probe patch passes,
  rc 0 — PYTHONPATH works end to end.
- **B known-bad:** removing top-level `class Sensor` from
  `borg/iot/devices.py` is still **unfixable dangling** (referenced
  in `devices.py` and `test_devices.py`) — fail-closed preserved.
- **C rename:** renaming `MockTangle` in `test_iota.py` only flags
  `MockTangle` dangling with **zero `__init__` findings**.
- **D two-file removal:** removing `MockTangle` from both test files
  with real `TangleClient` tests is clean; both test files rc 0.
- **E bad import:** `import nonexistent_pkg_xyz_9251` is still
  flagged unresolved.
- **Combined patch:** the #6815 parser patch plus the #9693
  CLI/scheduler patch together are Gate2-clean
  (`test_core.py` + `test_iot.py` rc 0).
- **Unit suite:** `test_patch_gate.py` passes 13/13 on the host.
- **Canonicalization:** after PR #7007, `server/queue/patch_gate.py`
  sha256 equals the host file (`4b82dcfa...`) and the repo-root stub
  is absent.

## Related findings

- Pre-existing failures in `server/tests/test_scheduler.py` (4
  failed on clean main, routing-chain assertions stale against the
  live backend order) were found during verification and queued as
  job #9697. They are unrelated to Borg; Gate2's package-root test
  selection (fix 6) keeps them out of Borg patches while still
  running them for `server/queue/scheduler.py` patches.
- The first 12-line version of this document merged via PR #6920
  (job #9256). Job #9698 expands it to this evidence-backed form.

## Operating rules

- The host file `/root/cios/queue/patch_gate.py` is the live Gate2;
  `server/queue/patch_gate.py` is its canonical repo copy. Any host
  change must land in the repo with matching sha256 in the same
  change window (backup kept at
  `/root/cios/queue/patch_gate.py.bak-20261211-9251`).
- Verify accuracy in the live path after every merge: run the real
  checks against a deliberately bad patch (must fail) and a clean
  patch (must pass). PR-merge state alone is not evidence — the
  Dec 10 false-dones and the Dec 11 PR #6988 false-done merge both
  merged green while the substance was broken.
- `jobs.state = ready-for-pr` does not open a PR. Opens are driven
  by `ready_for_pr` table entries (`pr_hold.queue_ready`), ordered
  by `morder`. When replacing a branch, purge or supersede its stale
  resume entry, or the pacer will merge the rejected branch.
