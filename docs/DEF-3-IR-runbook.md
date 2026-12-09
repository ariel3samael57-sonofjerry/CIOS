## DEF-3 IR Runbook

Account compromise: revoke HF/GitHub/Google/Telegram tokens via API; rotate OANDA/exchange keys server-side. Host isolation: mesh revoke, lane halt, snapshot logs. Evidence: snapshot before remediation. Notify Adam matrix.

HF tabletop dry-run: t=0 trigger, t=12s revoke token, t=45s isolate host, t=90s snapshot, t=180s report. Gaps: no Telegram revoke cmd (job:DEF-3-tele), timing variance 5s. All tests pass post-change.
