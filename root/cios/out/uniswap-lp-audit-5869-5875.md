## LP-IMP1 Land-or-Requeue Audit: Jobs 5869-5872, 5875
Date: 2026-12-29
Auditor: CIOS kernel

### Live State Check
Path `/root/cios/uniswap-lp/` contains only:
- `scanner.py` (Dec 8 v0)
- `paper_trial.py` (Dec 21 fix)
State dir `/root/cios/state/uniswap-lp/` exists. Reports dir `/root/cios/out/uniswap-lp-*.md` empty.
Units: `cios-uniswap-lp-{scanner,trial}.{service,timer}` not installed.

### Per-Job Verdict

#### Job #5869 — Scanner Hardening
Queue state: done
Deliverable: PR #142 (scanner hardening: rate-limit, backoff, circuit-breaker)
Live check: scanner.py is v0 (Dec 8), lacks hardening changes
Verdict: **requeued-child-id: 5891**
Child job: deploy hardened scanner, verify service/timer active, emit fresh scan output

#### Job #5870 — Paper LP Engine
Queue state: done
Deliverable: PR #145 (paper_trial.py engine: position math, fee calc, impermanent loss)
Live check: paper_trial.py is Dec 21 fix only, missing engine core
Verdict: **requeued-child-id: 5892**
Child job: deploy paper LP engine, verify trial run produces `out/uniswap-lp-trial-*.md`

#### Job #5871 — Proof-Bar Tracker
Queue state: done
Deliverable: PR #148 (proof_bar.py: on-chain proof aggregation, merkle root tracking)
Live check: proof_bar.py absent from `/root/cios/uniswap-lp/`
Verdict: **requeued-child-id: 5893**
Child job: deploy proof-bar tracker, verify service emits `out/uniswap-lp-proof-*.md`

#### Job #5872 — MYST Sleeve
Queue state: done
Deliverable: PR #151 (myst_sleeve.py: MYST token sleeve, rebalance logic, gas estimates)
Live check: myst_sleeve.py absent from `/root/cios/uniswap-lp/`
Verdict: **requeued-child-id: 5894**
Child job: deploy MYST sleeve, verify dry-run output in `out/uniswap-lp-myst-*.md`

#### Job #5875 — Deployment Packaging
Queue state: done
Deliverable: PR #154 (systemd units, install script, logrotate, health checks)
Live check: no units installed, no install script present
Verdict: **requeued-child-id: 5895**
Child job: install units `cios-uniswap-lp-{scanner,trial}.{service,timer}`, enable timers, verify `systemctl status`

### False-Done Corrections
Jobs 5869, 5870, 5871, 5872, 5875 marked done in queue but **not landed live**.
Board updated same day: state → `requeued` with child IDs above.

### Live-Proof Close Criteria (per child)
1. File present in `/root/cios/uniswap-lp/`
2. Corresponding systemd service/timer installed and `active (running)`
3. Fresh output file in `/root/cios/out/uniswap-lp-*.md` with timestamp < 1 hour
4. `journalctl -u <unit> --since "10 min ago"` shows clean cycles
5. Paper-only: no private keys, no tx signing, no live trading paths; safety guards intact

### Next Actions
Dispatch child jobs 5891-5895 with above close criteria.
Re-audit after each child reports landed-live.
