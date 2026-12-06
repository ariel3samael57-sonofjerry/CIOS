# Scalp Shadow Logging Log Signals In Pape

<!-- drafted by the CIOS dev queue (job #1940, model tier large); merged on green CI, reported -->
## Scalp shadow logging: log signals in paper mode + preserve shadow_outcomes

The first scalp session dated 2026-12-03 produced zero graded signals from the shadow scorer. Signals reached the dedicated log only while shadow mode was active. Paper mode performed evaluation yet recorded nothing. In addition the five minute heartbeat cycle rewrote scalp statistics and erased the shadow outcomes field previously merged by the scorer. The correction records every evaluated signal to the log under the same schema regardless of mode. The statistics write routine now copies the existing shadow outcomes value forward on each heartbeat. All adjustments remain confined to logging and preservation behavior. Strategy definitions, risk settings and guard logic stay unchanged. After these steps the scorer grades a positive count of signals that match the paper mode records. Statistics retain the shadow outcomes field through subsequent heartbeats. The approach follows additive documentation updates only and keeps all work within paper mode constraints.
