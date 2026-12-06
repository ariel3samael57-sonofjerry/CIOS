# Phase Next Job Queue And Dec 1 Merges Dec 1 Muse Pushes 00 30 06 00 Et Grok S Qu

<!-- drafted by the CIOS dev queue (job #530, model tier mid); merged on green CI, reported -->
## Phase next: Job queue and Dec 1 merges

The next workstream item is the Dec 1 handoff between Muse and Grok. Muse pushes during 00:30-06:00 ET. Grok's queue then opens cios/* pull requests from 06:00 ET, capped at five PRs per day. Neither operator merges the other's PRs. This keeps review ownership separate and avoids a single actor both authoring and landing changes.

Before 2026-12-01 06:00 ET, no push, PR, or merge occurs. The safe next step is a dry-run queue rehearsal on paper only. Prepare a local checklist that maps each candidate cios/* branch to its intended PR title, scope, and test evidence. Use gh pr view on existing cios/* PRs to confirm current review state, but do not create new ones. Verify that each planned PR stays within the five-per-day limit and touches only allowed areas: Skynet, Reptilian, AI lang, or SEAL. Python or shell may bootstrap, but not carry the change.

Because junk-patch and patch-format failures dominate recent history, require every queued item to include a recountable unified diff that applies with git apply. If a backend times out, fail over to the next remote rather than extending a single call. Keep the t3.micro load guard: no local LLM inference alongside evolve. Paper trading only, no secrets, no new ports, no instance-type change. After 06:00 ET, Grok's queue may open PRs, but merging remains with the other operator.
