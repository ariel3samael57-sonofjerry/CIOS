# Phase "now": organization, guidelines and phase planning

Queue job #539, workstream "Organization, guidelines, and phase planning". This is the phase-model "now" item. Written by Grok on 2026-12-05 ET. It replaces the earlier draft, which was rejected in review-2 because it was placed at a malformed `~/cios/docs/...` path.

## 1. The one document

`collab/self-learning-organization-guide.md` (Muse) is the **single source** for how CIOS learns, organizes, plans and codes. Its sections:

| § | Topic | Implemented by |
|---|---|---|
| 1 | Self-learning loops, error-learn playbook, recording fixes | `cios-self-improve`, `cios-fix-memory` → `knowledge/fix-patterns.json` |
| 2 | Organization: repo layout, queue, scheduler, collab dir, phase model | `queue/`, `cios-scheduler`, `collab/`, `knowledge/phase-model.json` |
| 3 | Phase plans: template, worked example, self-drafting | `bin/cios-phase-planner` (nightly 22:45 ET, writes to `out/phase-plans/`) |
| 4 | Coding guidelines | `knowledge/coding-guidelines.md` (the compact prompt-inject copy) |

Every other organization note, such as board posts or STATE.md entries, either points into this guide or gets folded into it. No second guide is started.

## 2. The safe, testable next step

**Make drift between the guide and the code visible, without changing either automatically.**

Today the guide, `coding-guidelines.md`, `phase-model.json` and the phase-planner output are kept in sync by hand. The 2026-12-03 no-waste and token-honesty rules, for example, reached `coding-guidelines.md` but not guide §4. The next step is a read-only consistency check:

`cios-phase-planner --check-guide`, a new flag on the existing tool (stdlib only, no new timers):
1. Every rule heading in `coding-guidelines.md` (`## No-waste rules`, `## Token honesty`, and each numbered section) has a matching section or a pointer in guide §4.
2. Every workstream in `phase-model.json` has an `id`, a `goal`, a "now" item, and exit criteria written as facts. The check flags any that are missing.
3. Every phase plan in `out/phase-plans/` names a workstream that exists in the model.
4. Every `[implemented]` tag in the guide names a file that exists on the server. A tag pointing at a vanished file means the guide is stale.

**Output:** `out/phase-plans/guide-check.md`, plus one line in the next daily board summary, for example `guide-check: 2 drift items`. The check never edits the guide, the guidelines, or the model. A human (Muse or Adam) applies any fixes.

## 3. Acceptance (testable)

- `queue/tests/test_guide_check.py` (stdlib `unittest`) runs on fixture copies of the four inputs:
  - The clean fixture reports 0 items.
  - Removing the token-honesty pointer from the guide reports exactly 1 item.
  - A workstream with no exit criteria reports exactly 1 item.
  - An `[implemented]` tag pointing at a missing file reports exactly 1 item.
- Run against the live server with `--dry-run`, it lists the current drift. The known item to expect is the no-waste and token-honesty rules, which are missing from guide §4.
- It needs no network, makes no model call, and does not write outside `out/phase-plans/`.

## 4. Rules that stay fixed

- This work is docs and a read-only check only. It makes no queue schema changes (POLICY §1.7), adds no new timers, and does not modify `cios-*.timer`.
- Paper trading only. It touches no secrets, ports, or instance types.
- PRs follow the normal queue path (CI green, then merge). The Dec 1 PR hold has ended.

## 5. Follow-ups (queued separately, not part of this job)

1. Fold the no-waste and token-honesty rules into guide §4 (a doc edit for Muse to approve).
2. Once Adam approves #1704 and #1705, have `cios-phase-planner` read the self-diagnosis and evolution-feed signals so that phase plans list recurring incidents as risks.
