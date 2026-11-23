# evolution/

The closed loop's working state and audit trail. Everything here is
committed (the loop commits its own state changes), so the full history
of the language's self-evolution is in git.

- `state.json` — per-item status (pending/done/blocked), attempt counts,
  last cycle. The loop reads this to pick the next item. **Do not edit
  by hand** except to unblock an item (set its status back to `pending`)
  or to record Adam's G8 decision (see below).
- `ecosystem.json` — agent roles + knowledge entries (Drive 1.1.0
  structure, kept). The governor stays disabled by design.
- `log/` — one JSON record per cycle step: what changed, why, which
  research motivated it, verification + test evidence, commit hash.
- `features.jsonl` — feature-store candidates (secondary research
  backlog, from the observer / Part F threads). The roadmap takes
  priority; this is the backlog for when the roadmap is exhausted.
- `experience.jsonl` — self-debug experience log (error code → fix).
- `proposals/` — observer proposals (top-ranked feature candidates).
- `sketches/` — Drive 1.1.0 `std/*.ai` design sketches (future syntax,
  not compilable — see `sketches/README.md`).
- `G8-APPROVED.md` — **does not exist yet, deliberately.** Create this
  file (a short note of Adam's decision) to let the loop implement G8
  (gradual typing) when it reaches it in Phase 6. Without it, the loop
  records a decision-gated skip and moves on.

The loop runs in its own worktree (`~/cios/queue/work/lang-ailang-loop`,
branch `ec2/lang-ailang-loop`) on a weekly cron (Sunday 05:00 ET). To
stop it: remove the cron entry. To roll back a step: `git revert` its
commit — one commit per step.
