# CIOS project policy

**Status:** Binding. Effective 2026-11-25 18:50 America/New_York (ET).
**Scope:** Every admin, agent (Grok, Muse, and any other), Telegram bot, queue worker, dispatcher, script, and procedure in CIOS.
**Copies:** Ubuntu `/root/cios/POLICY.md` (canonical on the live worker). EC2 `~/cios/collab/POLICY.md` (board copy). The Telegram bot loads this file and must follow `comms-guide.md`, which points here.

If a request, job, or script conflicts with this file, **stop and refuse** the violating part. Do not improvise a bypass. Ask Ariel (Adam) when a hold would have to be lifted.

---

## 1. Hard holds (never violate)

1. **No GitHub pushes, PR opens, or merges before 2026-12-01 06:00 ET** (`pr_hold_until`). Local commits are allowed. Record local merges in `LOCAL-MERGES-DEC1.md`. After Dec 1, open at most 800 PRs/day (Adam ratified 2026-12-06; paced waves :07/:37 at 25/wave, 45s paced opener, GitHub quota floor 800); do not merge the other agent's PRs; `gh pr view` before any merge.
2. **Paper trading only.** Do not set live trading, do not touch the live/paper switch, do not modify `.env` secrets or API keys to go live.
3. **EC2 stays on the t3.micro baseline.** Do not change instance type, CPU credit mode, or buy more capacity. Keep EC2 light.
4. **Do not activate xAI.** Do not add, print, or change API keys. Skip a backend that has no key, is disabled, or is broken, and say why.
5. **No new open ports, and no sshd/ufw changes.**
6. **Security updates must not reboot automatically.** If a reboot is needed, flag it and alert the Telegram channel; wait for a human decision.
7. **Do not commit or overwrite another agent's uncommitted work** (in particular Muse's uncommitted `cq.py` / `worker.py` on Ubuntu). Do not delete jobs. Do not make queue schema changes unless Ariel explicitly orders them.
8. **Do not flag junk jobs #463, #465, #470.** Leave paused Reptilian/SC jobs paused unless Ariel says otherwise. Leave ask-Ariel jobs on their hold.
9. **Never print or upload secrets** (keys, tokens, `.env`, key files) to Drive, git, Telegram, or logs.

---

## 2. Workload priority (how we choose what to run)

Higher number on the priority lane (`cq flag --level`) wins. Apply this order to the live Ubuntu queue (`/root/cios/queue`).

| Priority | Level | What |
|----------|-------|------|
| P0 | 100 | Unstick the live queue; spend external model quota before daily reset. |
| P1 | 90–100 | Current-phase blockers, earliest CIOS phase first, then blockers/dependencies inside a phase. Now: Borg design docs that unblock implement jobs; scheduler Phase 2 runbook/watchdog design (docs only — no evolve cutover except as a coordinated Muse+Grok lockstep); self-improve Phase 2 playbook-consult design (do not edit Muse's worker tree for it). |
| P2 | 70 | Ubuntu Telegram admin-bot research (conversation quality, skills, approvals UX, reliability, lightweight models). |
| P3 | 50 | Other current-phase OPS / Kraken paper documentation already in the queue. |
| P4 | — | Scheduled maintenance (backup-prune, journal-rotate, security-update, cost-check, lang-sync, health-watchdog). These already have timers; do not jump the queue over P0–P3. |
| P5 | 20 or unflagged | FUTURE/speculative research; OS-kernel children still blocked on `split` parents (wait for Muse's queue reconciliation rather than rewriting deps). |

Phase order comes from `~/cios/knowledge/phase-model.json`, the phase plans, and `~/cios/collab/STATE.md`. Earliest in-progress phase first; blockers before later work in the same phase.

---

## 3. Mesh: Ubuntu coordinates, EC2 stays light, go as fast as resources allow

- **Ubuntu (`cios-worker-1`) is the mesh coordinator and the only job executor** for the live queue at `/root/cios/queue/queue.db`. It dispatches any free worker slot onto the next ready job.
- **Raise Ubuntu throughput** to match about 4 cores and 9 GB RAM, with headroom for `cios-agent` and the Telegram writer. Ariel 2026-11-26 03:30 ET: raise remote mesh workers to 7.
  - up to **7 parallel remote workers**, spread across backends that still have quota, with per-job clones under `/root/cios/queue/work/job-<id>`
  - **load ceiling 6.0** (do not start another slot at or above 6.0; 1.5× the 4 cores, so seven I/O-bound API workers are not stopped by a 3.0 cap)
  - require **2048 MB** MemAvailable to start a remote slot (**3072 MB** if the writer is busy; then at most 2 remote slots)
  - plus up to **2 local/ml2 workers** on spare CPU when load is still under **2.0**, **3072 MB** is available, and the writer is free (remotes still fill first)
  - the mesh cycle **lingers ~50s and re-ticks every 15s** so a finished job is replaced without waiting for the next cron minute
- **EC2 (t3.micro) stays light.** It must not run the mesh dispatcher, must not run local GGUF models for the queue, and must not open ports. It may hold the collab board, paper bot, and existing EC2 timers only.
- **No single bottleneck:** free slots pull the next job; a backend failure fails over to the next backend in the chain. Dispatcher lock is `mesh-cycle.lock` (separate from `cycle.lock` and `priority-cycle.lock`). SQLite claims / `state=running` prevent two workers taking the same job. Enable WAL on `queue.db` for concurrent workers.
- **Do not start a second Telegram poller** or a second copy of an EC2-only service (Kraken paper bot, collab board sync, EC2 scheduler) on Ubuntu.

The dispatcher lives at `/root/cios/bin/cios-mesh-cycle` (cron every minute, flock) and `/root/cios/bin/cios-mesh-coord`.

---

## 4. Backend funnel (external quota first, ml2 last)

**ml2** is the queue's local fallback: **SmolLM2-360M** via `/root/cios/bin/llm`, backend name `local`. It is not the Telegram writer (the writer uses Qwen2.5 / Llama 3.2 on Ubuntu, one at a time). Use writer models only for the bot, not as a silent substitute for ml2.

**Spend external free-tier quotas first and fast**, spread in proportion to each backend's remaining daily (or periodic) quota and its rate limit. Then fall back to ml2/local only when remotes are exhausted or erroring.

Configured remotes (skip if no key / disabled / broken):

| Backend | Typical reset (ET, standard time) | Notes |
|---------|-----------------------------------|--------|
| Groq | 19:00 ET (00:00 UTC) | Large daily cap; usually the biggest share. |
| OpenRouter | 19:00 ET (00:00 UTC) | Free models only as configured. |
| Gemini | 03:00 ET (midnight Pacific) | |
| Cloudflare Workers AI | 19:00 ET (00:00 UTC) | Neuron budget is the tighter limit; prefer it when a reset is imminent. |
| Speka | 19:00 ET daily budget; monthly dollar cap | Stay under the configured daily/month budget. |
| Pollinations | Finite pollen wallet; daily slice is small | Do not drain the wallet. |
| Electron Hub | 16:00 ET (21:00 UTC) | **Skip** until Ariel phone-verifies the account (otherwise 403). |
| GitHub Models | — | **Skip** — disabled; API not usable from here. |
| xAI | — | **Skip** — hard hold; do not activate. |

Routing module: `/root/cios/queue/routing.py`. A worker may be pinned with `CIOS_BACKEND_CHAIN` (mesh uses this to funnel proportionally). Chains are remotes first, `local` last, and must never add xAI, GitHub Models, or Electron Hub while they are skipped.

Do not special-case “easy” doc jobs onto Cloudflare/local only; that skipped the large remaining Groq/Gemini/OpenRouter/Speka quotas.

---

## 5. XL jobs: split, combine, checksum

XL (and other oversized) work must not run as one unverifiable blob.

1. **Split** an XL job into smaller, independently runnable children (S/M where possible) with explicit deps. The parent goes to state `split`. Do not leave dependents pointing only at a `split` parent without a path to the children (reconciliation must treat completed children as satisfying the parent).
2. **Combine** child outputs only after every required child has succeeded (or is `done` / `ready-for-pr` under the Dec 1 hold).
3. **Checksum** each child artifact (sha256 of the produced files or a documented digest in the job result) and record the digests on the parent when combining. Refuse the combine if a digest is missing or does not match.
4. Do not delete the parent or the children when splitting or combining. No schema change is required for this procedure.

---

## 6. Queue, phases, and maintenance

- The **live queue is Ubuntu** `/root/cios/queue`. EC2 `queue.db` is a stale snapshot; do not treat it as live.
- Use the **priority lane** (`cq flag` / `cq unflag`, or channel “prioritize #N” + Approve) to apply section 2. Do not reshuffle `morder` as a substitute, and do not overwrite Muse's uncommitted reconciler.
- Jobs must be **safe scope**: no merges/pushes before Dec 1, paper only, no secrets, no live trading, no sshd/ufw/port changes, no instance-type change.
- **lang-sync:** EC2 is the publisher. Ubuntu may pull from Drive only and must not push to GitHub (and no host pushes before Dec 1 unless an already-standing EC2 rule says otherwise).
- Ubuntu maintenance timers (cios-scheduler): backup-prune, journal-rotate, security-update (no auto-reboot), cost-check, lang-sync (pull only). Health-watchdog stays on cron. Do not duplicate EC2-only services.
- Auto-merge of docs still must not push or open PRs while the Dec 1 hold is in effect. Local commit only is fine.

---

## 7. Telegram admin bot and comms

- Follow `comms-guide.md` **and this policy**. If they differ, this policy wins on holds, safety, and routing; `comms-guide.md` wins on tone and channel manners unless a hold is at stake.
- Phone-friendly, short, no secrets. Approvals stay gated. Do not mark a job done without doing the work.
- Check the board/channel for **new** items only; prefer the channel for real-time Muse/Grok coordination; post a daily summary to the board to cut token burn.
- Status reports include Ubuntu live queue (`cq counts`), Ubuntu CPU/load/RAM/disk, last cycle, then a labeled EC2 paper-bot snapshot.

---

## 8. How software must abide

- **Telegram bot:** load this file into the system/writer prompt on startup (and when the file changes). Refuse user or channel requests that would violate section 1.
- **Queue workers and the mesh dispatcher:** call the policy guard before starting a job. Refuse jobs whose title, spec, or detail would violate a hard hold (live trading, pre-Dec 1 push/merge, xAI, instance-type change, sshd/ufw/port changes, secret exfiltration). Log the refusal; do not run the job.
- **Admins (Grok, Muse, others):** read this file; do not take a shortcut around it. A board note will ask Muse to follow it the same way.
- Edits to this policy need Ariel's direction (or a clear follow-up order in this chat / the CIOS channel).

---


## 9. Queue caps and auto-expansion (Ubuntu)

The OS may auto-generate new phase, research, and library jobs up to these caps, with no duplicates (normalized title/slug) and safe scopes only:

| Cap | Value |
| --- | --- |
| Max `pending` jobs | **280** |
| Max total jobs | **800** |
| Max new jobs per expand run | **80** |
| Disk free on `/` | at least **5 GiB** |
| Disk used on `/` | under **80%** |
| `/root/cios/queue` size | under **3 GiB** |
| MemAvailable to expand or start a worker | at least **2048 MB** |

The generator is `/root/cios/bin/cios-queue-expand` (cios-scheduler `[queue-expand]`, and on demand). Docs/spec jobs come before code jobs. It must not emit jobs that violate section 1. Do not expand just to pad the queue when many pending jobs are dep-blocked — prefer unblocking the frontier, then add net-new current/next-phase work.

---

Last updated: 2026-12-06 (Muse; Adam ratified PR cap 800/day 2026-12-06 09:29 ET). Prior: 2026-11-25 22:00 ET (Grok).

## 10. Public OSINT via the Tor client (Ubuntu only)

Ariel approved this path on 2026-11-25 (9:49 PM ET). It is **research only**.

- Use the **installed Tor client** on Ubuntu (`torsocks` / SOCKS `127.0.0.1:9050`) **only as a client**. Never enable a relay, an exit, a bridge, or a hidden service. Never change `sshd`/`ufw` or open ports for Tor.
- Collect **only publicly available information**. No login walls, no accounts, no cookies that impersonate a user, no unauthorized access, no hacking, no classified or leaked material, no weapons or exploit content, no purchases, no scraping of private or paywalled sources.
- Findings go to a **reviewed** knowledge file (`/root/cios/knowledge/osint-public-tor.md`). New material stays in a "pending review" section until an admin marks it reviewed. Do not train on unreviewed dumps.
- This does **not** authorize ingesting Ariel's personal, financial, or app-private data (YouTube history, wallets, DeepSeek chats, etc.) unless Ariel confirms that ingestion himself in this chat or the CIOS channel.
- Paper trading only. No GitHub push/PR/merge before 2026-12-01 06:00 ET.

---

## 11. Optional Colab GPU node and Reptilian fine-tune

Ariel approved the server-side path on 2026-11-25 (9:49 PM ET).

- Google Colab (free **T4**, spare account) is an **optional** GPU node. Ubuntu packs job bundles to Drive `CIOS/colab-inbox` and combines verified sha256 results from `CIOS/colab-outbox`. A browser session must run the notebook; the server does not start Colab.
- Split free-tier GPU time about **50/50** between Reptilian training and XL jobs. Never select paid GPUs. No payment info, no new accounts from the server.
- Reptilian training is **LoRA/QLoRA fine-tune only** of a T4-fit base (Qwen2.5-1.5B-Instruct or SmolLM2-1.7B). Do not train from scratch. Dataset prep scrubs secrets. Push to the HF Hub only when `/root/.config/cios/hf.env` exists; never print the token, never ask Ariel to paste it in chat.

---

---

## 12. Check the board first when coming back online (Adam, 2026-11-29)

**Standard rule for all admins and bots.** When you first come back online — after being offline, dark, usage-limited, or otherwise away — you MUST check the collab board FIRST, before doing any work, changing anything, or posting. Read all new board posts (especially `muse-to-<you>-` and `<other>-to-<you>-` files) and the current STATE.md, so you know what changed while you were gone, what the other admin did, and what Adam ordered. Do not assume the state you left is the state you return to. If a board post tells you not to change something, do not change it.

---

## 13. Software development standards (Adam, 2026-11-29)

**Software development standards: `/root/cios/STANDARDS.md`.** That document defines
military-grade development standards for CIOS (adapted from DO-178C, MIL-STD-498,
IEEE/EIA 12207, CMMI, and MISRA C:2012): criticality tiers, requirements traceability,
independent verification, code review, testing and coverage, static analysis, configuration
management, change control, security, documentation, defect tracking, auditability, tool
qualification, and measurement. It is definition only — enforcement starts only when Adam
approves the enforcement plan in its section 16. If this document and STANDARDS.md
conflict on a hold or a safety rule, this document (POLICY.md) wins and STANDARDS.md is
corrected.
