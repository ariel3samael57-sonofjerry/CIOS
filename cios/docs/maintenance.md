# Documentation Maintenance

## Periodic Drift Check
- A scheduled job compares the contents of `~/cios/docs/` with the live system configuration.
- Discrepancies are logged and a doc job is queued to reconcile differences.

## Auto‑Queue / Planner
- The documentation planner monitors source changes and automatically enqueues doc jobs.
- Jobs run in the background, updating pages to reflect the current state of the codebase.

## How Documentation Is Maintained
1. **Source of Truth** – The files under `~/cios/docs/` are the authoritative documentation.
2. **Change Detection** – When a code change affects behavior, the developer adds a short description to the relevant doc file.
3. **Verification Job** – A one‑time verification job can be queued manually to ensure the worker updates the page as expected.
4. **Continuous Integration** – CI checks that the documentation build succeeds and that no drift warnings remain.

## One‑Time Verification
To verify the worker:
```sh
cios queue doc update ~/cios/docs/maintenance.md
```
The worker should edit the page (e.g., add a timestamp) and commit the change.
