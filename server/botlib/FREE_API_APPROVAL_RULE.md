# Standing rule: free APIs needing a signup are never auto-registered

Set by Adam, 2026-11-28. This applies to every agent, self-dev loop, and
future survey working on the CIOS bots -- not just the agent that wrote it.

- Whenever the system finds a free API that requires a signup/account, do
  NOT sign up for it automatically. Do NOT create accounts, do NOT request
  API keys, do NOT enter Adam's email anywhere.
- Instead, surface it to Adam as a prompt or a list so he can decide and
  approve it himself, one by one.
- The list lives in the run log `~/workspace/financial-data-sources-2026-11-28.md`
  ("APIs and access" section) and in the machine-readable catalog
  `botlib/datasources.py` (`SOURCES`): every free-account entry carries
  `needs_adam_approval: True`, plus `signup_notes` (what the signup
  involves, free-tier rate limits) so Adam can judge each one.
- Only no-account (fully public, no key) sources may be integrated without
  asking. Paid sources are never bought without Adam's explicit approval.
- Scraping follows the same spirit: public data only, robots.txt respected,
  polite rate, honest User-Agent, cache results, fail loudly on layout
  change (see `botlib/scrapers.py`).
