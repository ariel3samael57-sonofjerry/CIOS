# Path-pollution cleanup 2026-12-26 (job #17279)

Canonical rule: live trees live under `server/<tree>/...`; other unique repo
content moves to its remainder path. `spec_gate.canonicalize_path` now enforces
this at queue time (root/, ~/, cios/, /root/, leading / normalized; unmappable
host targets rejected and cleared). Full per-file manifest:
`docs/path-pollution-manifest-2026-12-26.tsv`. Pre-deletion archive on Contabo:
`/root/cios/state/path-pollution-archive-20261226/` (tarball + manifest).

Polluted files removed: 317 (root/ 210, ~/ 83, cios/<live-tree>/ 22, bare OTAN fragments 2).

## Dispositions

- canonical_from_live_otan: 4
- delete_canonical_exists_archive: 9
- delete_fragment_live_exists_list_for_sync: 19
- delete_fragment_no_live_archive_list: 30
- move_unique: 251
- move_unique_repo_module: 4

## Canonical from live (OTAN, live is source of truth)

- `server/security/siege-intel/nation/run_match.sh` (2045 B, live)
- `server/security/siege-intel/nation/nation_match.seal` (15450 B, live)
- `server/security/siege-intel/nation/nation_reduce.seal` (9534 B, live)
- `server/queue/spec_gate.py` + `server/queue/test_spec_gate.py` (live, with canonicalization)

## Deleted fragments whose canonical server/ path is for the live-sync job

- `cios/bin/cios-agent` -> `server/bin/cios-agent` (fill from live)
- `cios/bin/cios-hourly-digest` -> `server/bin/cios-hourly-digest` (fill from live)
- `cios/bin/cios_agent_skills/__init__.py` -> `server/bin/cios_agent_skills/__init__.py` (fill from live)
- `cios/bin/cios_agent_skills/readonly_reports.py` -> `server/bin/cios_agent_skills/readonly_reports.py` (fill from live)
- `cios/bin/queue-planner` -> `server/bin/queue-planner` (fill from live)
- `cios/bin/test-readonly-reports.py` -> `server/bin/test-readonly-reports.py` (fill from live)
- `root/cios/bin/cios-reference-sync` -> `server/bin/cios-reference-sync` (fill from live)
- `root/cios/bin/cios-t4-auto-pack` -> `server/bin/cios-t4-auto-pack` (fill from live)
- `root/cios/bin/queue-planner` -> `server/bin/queue-planner` (fill from live)
- `root/cios/bin/tg-approvals-handler` -> `server/bin/tg-approvals-handler` (fill from live)
- `root/cios/forexbot/lock_proof.py` -> `server/forexbot/lock_proof.py` (fill from live)
- `root/cios/forexbot/out/carry-sleeve-verdict-2026-12-11.md` -> `server/forexbot/out/carry-sleeve-verdict-2026-12-11.md` (fill from live)
- `root/cios/forexbot/out/exp2-session-2026-12-10.md` -> `server/forexbot/out/exp2-session-2026-12-10.md` (fill from live)
- `root/cios/forexbot/out/exp3-pairgate-2026-12-10.md` -> `server/forexbot/out/exp3-pairgate-2026-12-10.md` (fill from live)
- `root/cios/forexbot/out/exp4-sideways-2026-12-10.md` -> `server/forexbot/out/exp4-sideways-2026-12-10.md` (fill from live)
- `root/cios/forexbot/out/weekly-scorecard.md` -> `server/forexbot/out/weekly-scorecard.md` (fill from live)
- `root/cios/krakenbot/krakenbot/yield_scanner.py` -> `server/krakenbot/krakenbot/yield_scanner.py` (fill from live)
- `root/cios/queue/pr_hold.py` -> `server/queue/pr_hold.py` (fill from live)
- `root/cios/security/gov-ban-rollback.sh` -> `server/security/gov-ban-rollback.sh` (fill from live)

## Deleted fragments with no live counterpart (archived, not re-homed as stubs)

- `cios/bin/cios-hourly-digest-verify` -> `server/bin/cios-hourly-digest-verify` (delete_fragment_no_live_archive_list)
- `cios/bin/cios-iso-build` -> `server/bin/cios-iso-build` (delete_fragment_no_live_archive_list)
- `cios/bin/cios-toolchain-rust` -> `server/bin/cios-toolchain-rust` (delete_fragment_no_live_archive_list)
- `cios/krakenbot/expectancy.c` -> `krakenbot/expectancy.c` (delete_canonical_exists_archive)
- `cios/krakenbot/fitness.c` -> `krakenbot/fitness.c` (delete_canonical_exists_archive)
- `cios/krakenbot/paper_report.c` -> `krakenbot/paper_report.c` (delete_canonical_exists_archive)
- `cios/krakenbot/paper_risk.c` -> `krakenbot/paper_risk.c` (delete_canonical_exists_archive)
- `cios/krakenbot/pareto.c` -> `krakenbot/pareto.c` (delete_canonical_exists_archive)
- `cios/krakenbot/vwap.c` -> `krakenbot/vwap.c` (delete_canonical_exists_archive)
- `cios/queue/work/CIOS/CIOS` -> `server/queue/work/CIOS/CIOS` (delete_fragment_no_live_archive_list)
- `cios/queue/work/CIOS/contrib/ai-lang` -> `server/queue/work/CIOS/contrib/ai-lang` (delete_fragment_no_live_archive_list)
- `root/cios/bin/cios-iso-build` -> `server/bin/cios-iso-build` (delete_fragment_no_live_archive_list)
- `root/cios/bin/cios-queue-flow-watch.py` -> `server/bin/cios-queue-flow-watch.py` (delete_fragment_no_live_archive_list)
- `root/cios/bin/scan` -> `server/bin/scan` (delete_fragment_no_live_archive_list)
- `root/cios/botlib` -> `server/botlib` (delete_fragment_no_live_archive_list)
- `root/cios/colab/pack_continuous_batch.py` -> `colab/pack_continuous_batch.py` (delete_canonical_exists_archive)
- `root/cios/forexbot/harness/weekly_scorecard.c` -> `server/forexbot/harness/weekly_scorecard.c` (delete_fragment_no_live_archive_list)
- `root/cios/forexbot/out/century-data-notes-2026-12-11.md` -> `server/forexbot/out/century-data-notes-2026-12-11.md` (delete_fragment_no_live_archive_list)
- `root/cios/forexbot/out/signal-candidates-2026-12-11.json` -> `server/forexbot/out/signal-candidates-2026-12-11.json` (delete_fragment_no_live_archive_list)
- `root/cios/forexbot/repair_trades.c` -> `server/forexbot/repair_trades.c` (delete_fragment_no_live_archive_list)
- `root/cios/krakenbot/yield` -> `server/krakenbot/yield` (delete_fragment_no_live_archive_list)
- `root/cios/queue/CIOS-design` -> `server/queue/CIOS-design` (delete_fragment_no_live_archive_list)
- `root/cios/queue/diff_gate.py` -> `server/queue/diff_gate.py` (delete_fragment_no_live_archive_list)
- `root/cios/queue/park_blocked.c` -> `server/queue/park_blocked.c` (delete_fragment_no_live_archive_list)
- `root/cios/queue/retry_hardstop.c` -> `server/queue/retry_hardstop.c` (delete_fragment_no_live_archive_list)
- `root/cios/queue/reviews` -> `server/queue/reviews` (delete_fragment_no_live_archive_list)
- `root/cios/queue/work/CIOS-design` -> `server/queue/work/CIOS-design` (delete_fragment_no_live_archive_list)
- `root/cios/queue/work/CIOS/contrib/ai-lang` -> `server/queue/work/CIOS/contrib/ai-lang` (delete_fragment_no_live_archive_list)
- `root/cios/queue/work/CIOS/contrib/reptilian` -> `server/queue/work/CIOS/contrib/reptilian` (delete_fragment_no_live_archive_list)
- `root/cios/queue/work/CIOS/contrib/seal` -> `server/queue/work/CIOS/contrib/seal` (delete_fragment_no_live_archive_list)
- `root/cios/queue/work/CIOS/design` -> `server/queue/work/CIOS/design` (delete_fragment_no_live_archive_list)
- `root/cios/queue/work/CIOS/lang/skynet` -> `server/queue/work/CIOS/lang/skynet` (delete_fragment_no_live_archive_list)
- `root/cios/security/classifier.py` -> `server/security/classifier.py` (delete_fragment_no_live_archive_list)
- `root/cios/security/otan/rootkit-scan.py` -> `server/security/otan/rootkit-scan.py` (delete_fragment_no_live_archive_list)
- `root/cios/security/siege-intel/nation/otan-match-fix.sh` -> `server/security/siege-intel/nation/otan-match-fix.sh` (delete_fragment_no_live_archive_list)
- `root/cios/security/zero-trust.md` -> `server/security/zero-trust.md` (delete_fragment_no_live_archive_list)
- `root/kamatera-boinc-repair.sh` -> `server/bin/kamatera-boinc-repair.sh` (delete_fragment_no_live_archive_list)
- `~/cios/docs/README.md` -> `docs/README.md` (delete_canonical_exists_archive)
- `~/cios/docs/scheduler-evolve-lockstep-runbook.md` -> `docs/scheduler-evolve-lockstep-runbook.md` (delete_canonical_exists_archive)

Unique content moved to canonical paths: 255 files (see manifest).
Remaining `cios/` tree is the repo module tree (not live-tree duplicates) and is untouched.

## Correction (same day)

Two moved files landed on paths that were existing directories (`evolve`, `token-gpu/provider-client`), clobbering 159 files in the squash merge. Restored in the follow-up PR; the moved files now live at `evolve/design-overview.md` and `token-gpu/provider-client/client.py`.
