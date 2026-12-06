# Repair Hourly Digest Verification Agains

<!-- drafted by the CIOS dev queue (job #2375, model tier large); merged on green CI, reported -->
## Design

The repair targets hourly digest verification by aligning it directly with the main builder output. Changes focus on the verification path in the scheduler and journal layers to ensure each digest matches builder records before any merge step. This approach uses an additive update that preserves existing ring buffers and sequence tracking while inserting a single cross-check call after digest assembly.

Implementation proceeds through a remote verification node first to confirm behavior under load before local integration. The plan isolates the verification routine to avoid side effects on console output or process scheduling. All modifications remain within the documented line limits for affected files and require full CI passage prior to any commit.

Verification now runs after each hourly collection cycle and reports mismatches via the existing event ring. This keeps the total added logic minimal and ensures failures surface early without altering core kernel boot or memory paths. The design supersedes prior attempts by enforcing builder parity at every digest emission point.
