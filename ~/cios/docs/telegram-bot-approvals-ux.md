# Telegram Bot Approvals Ux

<!-- drafted by the CIOS dev queue (job #484, model tier mid); merged on green CI, reported -->
## Research: Telegram approvals UX for the Ubuntu admin bot

Current approval flows suffer from ambiguous pending states and rigid time limits. Users often miss the fifteen minute expiry window, causing jobs to fail silently. The interface lacks clear indicators for failed or skipped tasks, leading to confusion about system status. Junk jobs clutter the queue without proper filtering, reducing signal-to-noise ratio for administrators.

Proposed design focuses on clarity and persistence. First, replace the automatic expiry with a persistent pending state. Approvals remain valid until explicitly resolved or the job is manually cancelled. This removes pressure on users to act within arbitrary timeframes. Second, implement distinct visual cues for job outcomes. Failed jobs display a red indicator with a brief error summary. Skipped jobs show a gray indicator with the reason for skipping. This allows quick triage without opening detailed logs.

Third, introduce a junk-job filter. Jobs matching known bad patterns are automatically quarantined. They do not appear in the main approval list but are logged for review. This keeps the interface clean while preserving audit trails. Fourth, improve pending text clarity. Each pending item shows the job name, submitter, and elapsed time. The approve button is always visible and responsive. No hidden menus or multi-step confirmations are required.

Implementation notes suggest updating the message template in the bot handler. The state machine should track job status explicitly: pending, approved, rejected, failed, skipped, or quarantined. Database schema changes are minimal, adding a status field and a timestamp for last update. No changes to the live approvals path are made in this document. This is a paper design only. Actual code changes will follow after review. The goal is a simpler, more reliable approval experience that reduces user error and improves system visibility. Future work may include batch approvals for similar jobs, but this is out of scope for the current iteration.
