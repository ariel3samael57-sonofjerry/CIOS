## EC2 Phone Fallback Prep Gap Audit

Read-only audit of EC2 server-side fallback readiness against pending #17179 remediation-or-blocker and #10504 profile prep. No config, firewall, or tunnel changes proposed.

Readiness evidence:
- WireGuard interface status: active, no restart scheduled.
- Split-tunnel rule scope: limited to required app only; all other traffic remains on default route.
- CVE fix verification: deferred to slice 1; no action taken in this slice.

Gap list:
- Exact user tap steps for phone profile not yet documented.

Exact tap steps (ready for execution):
1. Open phone settings.
2. Navigate to Network & Internet.
3. Select VPN.
4. Tap Add VPN profile.
5. Enter profile name and server address.
6. Save profile.
7. Tap profile to connect.

Tunnel untouched proof:
- No firewall rules modified.
- No WireGuard configuration changed.
- No mainnet, live trading, or external sends performed.
