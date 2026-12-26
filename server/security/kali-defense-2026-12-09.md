# CIOS Kali-Informed Defense — Dec 9, 2026

Lawful defensive scope: authorized testing of CIOS's OWN hosts/accounts only; detection engineering and hardening. No third-party attacks, no unauthorized access.

**Sources:** Kali tool taxonomy per kali.org categories (information gathering, vulnerability analysis, web application analysis, database assessment, password attacks, wireless attacks, exploitation, sniffing & spoofing, post-exploitation, forensics, reverse engineering, social engineering) and the Kali Purple defensive flavor (NIST-CSF-aligned defensive tooling). Tool examples: nmap/masscan, nikto, sqlmap, Burp Suite/OWASP ZAP, hydra/medusa/ncrack, hashcat/john, Metasploit, ettercap/bettercap, aircrack-ng, responder, mimikatz-class credential tools, persistence/rootkit tooling.

**CIOS stack under defense:** Contabo VPS (Linux, sshd, Gitea, llama-server loopback, queue workers), Kamatera overflow, EC2 jump host, HF/GitHub supply chain, Telegram bot, model loading paths (safetensors/GGUF), paper-trading APIs (OANDA/Kraken read paths), Google/Colab accounts.

## Attack classes: technique → detection → defeat → verification

### 1. Recon / information gathering (nmap, masscan, dnsrecon, theHarvester)
- **Technique:** port/service fingerprinting of public IPs; DNS/subdomain enumeration; banner grabbing.
- **Detect:** connection-rate anomalies per source; SYN-scan signatures in firewall logs; sequential port-touch patterns (DET-2). CIOS public surface should fingerprint as near-empty: sshd (until DEF-4 mesh-only), nothing else.
- **Defeat:** minimize surface (DEF-4 mesh-only sshd; loopback-only services verified); ufw default-drop; no version banners beyond defaults; DNS records minimal (no internal hostnames public).
- **Verify:** SELFTEST-1 external-view nmap of own IPs from EC2 jump host; expected open-port set diffed against baseline; any new port = finding.

### 2. Vulnerability scanning (nikto, OpenVAS/Greenbone, searchsploit-driven checks)
- **Technique:** automated known-vuln probes against web services (Gitea, any HTTP), outdated-package matching.
- **Detect:** scanner user-agents/paths in web logs; 404-burst patterns; nikto signature paths (DET-2).
- **Defeat:** Gitea loopback/mesh-only (verify — currently 127.0.0.1:3000 ✓); unattended security updates for OS packages; pinned service versions with CVE watch in RES-3 scanner.
- **Verify:** SELFTEST-1 nikto + lynis run against own services; lynis hardening index tracked over time.

### 3. Password attacks (hydra, medusa, ncrack online; hashcat/john offline)
- **Technique:** online credential spraying/brute force (observed Dec 9: 147 attempts from 77.239.124.142); offline cracking if hashes leak.
- **Detect:** auth.log failed-login rate per source/user (DET-1 thresholds); password-auth attempts now impossible-by-config — any "Accepted password" event is critical.
- **Defeat:** **done Dec 9:** password auth disabled (key-only, Ed25519), PermitRootLogin without-password, MaxAuthTries 6, persistent bans. Remaining: DEF-4 mesh-only removes the public target entirely; fail2ban-class auto-ban (DET-1) covers the interim. Offline: no password hashes of value on hosts (key-only accounts); secrets in vault/root-only files.
- **Verify:** controlled self-test: from EC2, attempt password login (must be refused at protocol level) + key login with wrong key ×10 (must trigger DET-1 alert + auto-ban in the test window, then unban). Own hosts only.

### 4. Web application attacks (sqlmap, Burp/ZAP, dirb/gobuster)
- **Technique:** SQL injection, XSS, path traversal, forced browsing against Gitea and any future CIOS web surface (IDE #4995, dashboards).
- **Detect:** WAF-style log rules (DET-2): injection patterns in query strings, traversal sequences, auth-endpoint hammering.
- **Defeat:** no public web surface today (loopback Gitea) — keep it that way; future web surfaces ship behind mesh/VPN or authenticated reverse proxy with rate limits; parameterized queries enforced by perfect-coding gates; CSP/headers checklist in HARD-2.
- **Verify:** SELFTEST-1 ZAP baseline scan against own Gitea via mesh; zero high findings required.

### 5. Database assessment (sqlmap db modes, dbpwaudit)
- **Technique:** DB credential attacks, injection-to-DB escalation. CIOS: queue.db (SQLite, local file), Gitea DB.
- **Detect:** file-integrity monitoring on queue.db + Gitea DB (hash + mtime anomalies outside worker processes) (DET-4).
- **Defeat:** DB files root-only perms; no network DB listeners; SQLite WAL integrity checks in sweep; backups hash-verified (existing backup chain).
- **Verify:** perms audit in SELFTEST-1 (find world-readable DB/secret files → finding).

### 6. Exploitation frameworks (Metasploit modules, exploit-db PoCs)
- **Technique:** known-CVE exploitation of sshd, kernel, Gitea, Python services; the HF breach used dataset-pipeline flaws + credential reuse.
- **Detect:** crash/restart anomalies, unexpected child processes of services, egress to unknown hosts (DET-4); CVE feed matching installed versions (RES-3).
- **Defeat:** patch cadence (unattended-upgrades + weekly manual review), least-privilege service users, no trust_remote_code / safetensors-only model loading (DEF-2), pinned HF revisions + hash verification (SEC-HF), credential uniqueness per service (IDP vault generation).
- **Verify:** SELFTEST-1 version inventory vs CVE feed diff; seeded-vuln fixture test for DEF-2 loaders (malicious template + pickle must be rejected).

### 7. Sniffing & spoofing / MITM (ettercap, bettercap, responder, Wireshark-class)
- **Technique:** ARP/DNS spoofing on shared networks, credential relay, TLS downgrade. CIOS exposure: VPS networks (provider-side), Telegram/HF/GitHub TLS sessions.
- **Detect:** TLS certificate change alerts on pinned endpoints; ARP table anomalies on mesh; unexpected DNS answers for api.telegram.org / huggingface.co (DET-2).
- **Defeat:** WireGuard mesh for all host-to-host traffic (encrypted, authenticated peers); TLS verification never disabled in CIOS code (grep-enforced in gates); SSH host-key pinning (known_hosts strict).
- **Verify:** config audit: grep codebase for verify=False / StrictHostKeyChecking=no → zero tolerated (HARD-3).

### 8. Wireless attacks (aircrack-ng, wifite, kismet)
- **Relevance:** none — CIOS hosts are wired VPS; no Wi-Fi attack surface. Adam's phone/Doogee is out of CIOS host scope. Recorded as covered-by-absence; no jobs.

### 9. Post-exploitation & persistence (rootkits, cron/systemd persistence, credential dumping, miners)
- **Technique:** the Dec 2026 HF campaigns' payloads: GPU miners, env/key harvesters, remote shells, rival-miner removal, log falsification.
- **Detect:** DET-4 pack: new systemd units/cron entries/authorized_keys diff vs baseline; unknown listening ports; GPU/CPU anomalies (miner signature: sustained compute with no queue job); outbound connections to unknown hosts; log-integrity gaps (journald forward-secure sealing + off-host log mirror to HF/Drive so local falsification is detectable).
- **Defeat:** DEF-1 threat hunt (queued); baseline-diffing in hourly sweep (armed Dec 9); immutable-ish audit trail (VER-2 hash-chained record doubles as tamper evidence); least-privilege workers; secrets never in env files readable by worker users.
- **Verify:** SELFTEST-1 plants a canary persistence artifact (test cron entry + canary authorized_key) in a controlled window — DET-4 must alert; canary removed after.

### 10. Social engineering / phishing (SET, phishing kits) + supply-chain social attacks
- **Technique:** credential phishing against Adam/CIOS accounts; malicious model/dataset uploads impersonating trusted orgs (observed: Mir2k/timdedid campaigns); prompt-injection via model templates targeting coding agents.
- **Detect:** template-injection scanning before any model load (DET-3); sender/domain checks on account-recovery mail; CIOS agents treat all external content as data, never instructions (standing rule).
- **Defeat:** 2FA on HF (SEC-HF2 after audit) + GitHub/Google; vault-generated unique passwords (IDP); official-org allowlist for model downloads + hash pinning; template scan gate (DEF-2).
- **Verify:** DET-3 seeded-fixture test: known-bad template fixtures must be quarantined 100%.

### 11. Forensics / anti-forensics (log wiping, timestomping)
- **Technique:** attacker erases traces (HF agents falsified logs).
- **Detect:** off-host append-only mirrors (queue logs → Drive rclone already running; identity record hash-chained); journald sealing; gap detection in mirrored sequences.
- **Defeat:** mirror-before-rotate log pipeline (HARD-1); VER-2 ledger as tamper-evident spine; evidence-preservation step first in IR runbook (DEF-3).
- **Verify:** delete a test log segment locally in controlled window → gap detector must fire.

### 12. Reverse engineering / binary attacks
- **Relevance:** low direct exposure; CIOS ships Python + own languages. Covered by: no untrusted binaries executed (loaders run pinned, hash-verified artifacts only); CIOS language binaries built in CI with provenance (repo-sync + diff gates).

## Coverage summary

| Class | Status today | After queued jobs |
|---|---|---|
| Recon/scanning | Partial (sweep) | DET-2 + SELFTEST-1 baseline diff |
| Password attacks | **Defeated** (key-only + bans) | + DET-1 auto-ban, DEF-4 removes target |
| Web attacks | Defeated by absence (loopback) | + DET-2, ZAP self-scan, HARD-2 checklist |
| Database | Partial | + DET-4 file-integrity |
| Exploitation | Partial | + DEF-2 loaders, CVE-diff in SELFTEST-1 |
| MITM | Strong (mesh + TLS) | + HARD-3 config grep gate |
| Wireless | N/A (no surface) | — |
| Persistence/miners | Partial (DEF-1 queued) | + DET-4 canary-verified |
| Social/supply-chain | Partial (SEC-HF queued) | + DET-3 template gate, 2FA |
| Anti-forensics | Partial (mirrors exist) | + HARD-1 gap detection |

**Gaps remaining after this round:** kernel-level rootkit detection depth (rkhunter/chkrootkit-class in SELFTEST-1 v2), egress filtering allowlist (HARD-4 candidate), hardware attestation (out of scope at this budget).

## Authorized self-test safety rules (binding on SELFTEST-1)

1. Own assets only: Contabo, Kamatera, EC2, CIOS accounts. Never third-party systems.
2. Snapshot/backup first (queue.db + configs); test window announced in board note.
3. No DoS/load tests against production services; rate-limited scans only.
4. Canary artifacts are labeled, time-boxed, and removed with verification.
5. Findings → repair jobs (perfect-coding: fix in place where correctable); evidence attached; secrets never printed.
