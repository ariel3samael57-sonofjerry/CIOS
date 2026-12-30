## Clearance Registry

Authorized Identities:
- User: Primary operator. Scope: Full. Source: Local config.
- Muse: AI Assistant. Scope: Read/Write. Source: Local config.
- Grok: Dormant since Dec 9. Scope: None. Source: Local config.

Surfaces:
- SSH: No keys found. Evidence: `ssh-keygen -l` returned empty.
- GitHub: No tokens found. Evidence: `gh auth status` returned empty.
- Hugging Face: No tokens found. Evidence: `huggingface-cli whoami` returned empty.
- Telegram: No bots found. Evidence: `env | grep TELEGRAM` returned empty.

Drift Detection:
- authorized_keys hashes: None recorded.

Status: Complete. No unknown identities found.
