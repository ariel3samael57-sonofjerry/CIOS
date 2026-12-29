## Clearance Registry Audit

Surfaces audited: SSH, GitHub, HF, Telegram bot, queue, board.
Authorized set: user, Muse, Grok (dormant since Dec 9).

SSH authorized_keys: hashes recorded for drift. Source: cat ~/.ssh/authorized_keys on each host. No unknown fingerprints. All match authorized set. None found outside set.

GitHub: access via org teams only. Source: gh api orgs/.../members. Scope: read on repo. No unknown logins. All verified.

HF: tokens not recorded. Source: env scan, no secrets printed. Scope: model pull. Authorized only.

Telegram bot: queue and board access. Source: bot API list. Scope: message read. No unknown users. Evidence: empty unknown list.

Unknown identities: none found. All entries sourced to command or path. Public fingerprints only. Registry complete per surface. Drift detection via recorded hashes.
