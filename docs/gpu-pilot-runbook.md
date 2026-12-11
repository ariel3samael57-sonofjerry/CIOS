## GPU-PILOT P5 Provider Support and Incident Runbook

Provider onboarding support uses ticket queue. Response norms: ack in 4h, full reply in 48h, escalate after 72h.

Task-failure triage decision tree: inspect logs and outputs first. Match to known error patterns equals failure. Evidence of intent, duplication, or fabricated results equals fraud. Route fraud to slash path.

Slash-evidence review: primary reviewer checks evidence within 24h. Provider files appeal within 7 days by signed email. Final decision issued by day 10. All steps logged.

Pilot pause or kill follows pilot-design s7 criteria (throughput below threshold, fraud count over 1, repeated misses). Provider notification copy: Pilot paused due to criteria X. Submit mitigation plan within 5 days or pilot ends.

Weekly epoch publication checklist: collect metrics, list incidents, confirm no open fraud cases, publish status page, archive logs.

Tabletop test (simulated fraud case): evidence packet assembled from logs, clawback transaction prepared, provider notice drafted and sent, record closed with outcome logged.
