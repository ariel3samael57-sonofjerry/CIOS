## SEC-OTAN14 gate
Block closure until (1) manual rerun=0 (2) next hourly=0 (3) root+hashes recorded.
Memory cap 256M; no live proof on merge alone.

## DECOMP2 #17094 2/2: False-Done Successors & Anti-Stub Gate

### Successor Verification (cq only)
1. Query ledger for proven false-dones (slice 1 / #17174).
2. For each, verify `cq` has a queued reopen or successor.
3. If missing, queue via `cq add` citing false-done evidence + live-proof acceptance.
4. Unproven-not-proven jobs are listed, not reopened.

### Anti-Stub Gate Live Proof
1. Run `tools/anti_stub_gate.py` on a known stub sample.
2. Verify gate fires live (exit code 1, specific error message).
3. Record gate live-fire evidence in job log.
