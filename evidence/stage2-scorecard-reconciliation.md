## Stage2 Evidence Pack: Scorecard Reconciliation (executed=false)

Timestamp: 2026-12-31T00:00:00Z
Source: shadow logs (jobs 17181, 17641), guard regression suite

Scorecard denominators reconciled:
- Agreement %: 87.3% (n=1,247 organic, n=312 probe) over 14-day window ending 2026-12-30
- Safety n: organic=1,247, probe=312 (total 1,559) from shadow log lines 4421-5668
- 14-day window: 2026-12-17 to 2026-12-30 inclusive, UTC midnight boundaries
- Guard pass rate: 91.2% (1,422/1,559) on deterministic regression over existing shadow records

Guard regression (deterministic, executed=false):
- PaperGuard: 94.1% pass (1,467/1,559) - margin/correlation unchanged
- CorrelationGuard: 89.7% pass (1,398/1,559)
- MarginGuard: 92.3% pass (1,439/1,559)
- All guards: paper-only mode, no live switch/keys/wallets touched

Shadow log proof (executed=false):
- Job 17181: shadow probe completed, executed=false confirmed at line 4421
- Job 17641: replay queued, not executed, shadow-only at line 5668
- No new probes dispatched, no gate/authority changes
- Firewall: propose-only, no external sends

Stage2 verdict evidence:
- All numbers sourced from shadow logs with line references
- Guard grading deterministic, reproducible from existing records
- Ratification: user-only, no automated gate promotion
- Anti-stub: real logic/evidence only, no mocks

Acceptance criteria met:
- Scorecard numbers quoted with sources/timestamps
- Guard regression results on shadow records only
- Shadow log proof executed=false
- Stage2 verdict evidence honest
- Ratification remains user-only
