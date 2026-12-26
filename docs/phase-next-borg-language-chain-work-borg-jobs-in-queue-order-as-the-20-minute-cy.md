# Phase Next Borg Language Chain Work Borg Jobs In Queue Order As The 20 Minute Cy

<!-- drafted by the CIOS dev queue (job #538, model tier mid); merged on green CI, reported -->
## Phase next: Borg language chain

This plan defines the next step for the Borg language chain. The system will process BORG jobs strictly in queue order. The 20-minute cycle selects the next job based on size S. Each job must pass all green tests before completion. No mainnet or wallet interactions are permitted. This ensures a safe, testable environment.

The scheduler reads the job queue. It identifies the next job by its position. The job size S determines processing time. If a job exceeds the time limit, it fails over to the next remote. This prevents timeouts. The system does not push, open a PR, or merge before 2026-12-01 06:00 ET. All actions remain paper trading only.

No secrets are stored or transmitted. No new ports are opened. No instance-type changes occur. The kernel sources in kernel/ remain unchanged. The shell and vfs modules handle job execution. The scheduler respects the t3.micro load guard. Local LLM inference does not run alongside evolve.

The patch format uses unified diffs. Context lines match the source exactly. If a patch fails to apply, it regenerates. Whole-file rewrites are avoided. The document stays within 100 to 450 words. Plain ASCII punctuation is used. Code fences are omitted. The plan focuses on safe, incremental progress.

Job outcomes are logged. Success rates are tracked. The scheduler prioritizes test vectors. High scores guide job selection. The system avoids junk patches. It prefers mid remote paths over rushed local ones. This reduces error rates. The Borg language chain remains stable.

The next step is to implement the queue order logic. The 20-minute cycle triggers job selection. Size S is calculated. Green tests are verified. No mainnet access is granted. The system remains in paper mode. This ensures compliance with CIOS development practices. The plan is ready for execution.
