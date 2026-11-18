# Fail2Ban SSHD Jail Setup

## Steps Performed
1. Installed the `fail2ban` package using the distribution package manager.
2. Created a new jail configuration for `sshd` in `/etc/fail2ban/jail.local`.
3. Configured the jail to monitor SSH brute‑force attempts:
   - Set `enabled = true`
   - Set `port = ssh`
   - Set `logpath = /var/log/auth.log` (or `syslog` on some systems)
   - Set `backend = auto`
4. Added a `filter` section for `sshd` (if not present) with default rules.
5. Whitelisted the local loopback address (`127.0.0.1`) and the current SSH client IP (`<CURRENT_SSH_CLIENT_IP>`) to prevent locking out the administrator.
6. Ensured SSH daemon authentication settings remain unchanged:
   - `PasswordAuthentication no`
   - `PubkeyAuthentication yes`
7. Verified SSH connectivity **before** enabling the jail using `ssh -o BatchMode=yes <user>@localhost` – success.
8. Started and enabled the fail2ban service.
9. Verified SSH connectivity **after** enabling the jail – success.

## Jail Status
- Jail `sshd` is **enabled** and **active**.
- Current ban list: empty (no bans yet).
- Log file tail shows fail2ban running: `fail2ban-server starting...`

## SSH Test Results
| Test | Command | Result |
|------|---------|--------|
| Before Jail | `ssh -o BatchMode=yes <user>@localhost` | Success |
| After Jail | `ssh -o BatchMode=yes <user>@localhost` | Success |

## Notes
- No changes were made to real wallets, `.env` files, or secret keys.
- The system was not rebooted.
- All operations were performed in paper/testnet mode only.
