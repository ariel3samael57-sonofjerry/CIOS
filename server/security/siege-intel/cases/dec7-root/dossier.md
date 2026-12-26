# SEAL SIEGE anomaly dossier — case dec7-root

Subject: 172.56.29.139 auth_mode=password window=2026-12-07T23
Source enrichment: ASN 21928 (T-MOBILE-AS21928 - T-Mobile USA, Inc., US), prefix 172.56.28.0/23, rDNS ue.tmodns.net.

## Evidence chain
- E1 auth footprint: 3 log lines from source in corpus; failed_preamble=0 accepted=1 distinct_users=1
- E2 session: first_accept=2026-12-07T23:35:05.329629+01:00 disconnect=2026-12-07T23:37:21.943471+01:00 session_seconds=136 normal_disconnect=1
- E3 carrier: asn_org=T-MOBILE-AS21928 - T-Mobile USA, Inc., US carrier_match=1 (owner carrier T-Mobile/Mint)
- E4 key bootstrap: bash_history_mtime=2026-12-07 22:37:21.951586618 +0000 installed_key_fp=SHA256:6VdmrHZITp0qeQ48lH68Z4PTwPweZi0B/8nC8ELdCYk key_bootstrap_match=1
- E5 concurrent baseline: baseline-key sessions in window=28 concurrent_baseline=1
- E6 fresh host: first_listen=2026-12-07T23:28:27.294979+01:00 vmi3826259 sshd[18406]: Server listening on 0.0.0.0 port 22. fresh_host=1
- E7 follow-on: hostile lines from source after 2026-12-07=0
- E8 config now: listenaddress 10.8.0.1:22; listenaddress 127.0.0.1:22; permitrootlogin without-password; passwordauthentication no; total 12; -rw-r--r-- 1 root root 105 2026-12-09 00-cios-hardening.conf; -rw------- 1 root root  27 2026-12-07 50-cloud-init.conf; -rw-r--r-- 1 root root  26 2026-10-17 60-cloudimg-settings.conf; /etc/ssh/sshd_config.d/00-cios-hardening.conf:PasswordAuthentication no; /etc/ssh/sshd_config.d/00-cios-hardening.conf:KbdInteractiveAuthentication no; /etc/ssh/sshd_config.d/00-cios-hardening.conf:ListenAddress 10.8.0.1; /etc/ssh/sshd_config.d/00-cios-hardening.conf:ListenAddress 127.0.0.1; /etc/ssh/sshd_config.d/50-cloud-init.conf:PasswordAuthentication yes; /etc/ssh/sshd_config.d/60-cloudimg-settings.conf:PasswordAuthentication no

## Hypotheses
- owner-activity: 10
- credential-stuffing: -4
- insider: 1

## Verdict
verdict=owner-activity confidence=high disposition=baseline
Propose-only: identity-class verdicts go to Adam. No account or firewall action taken.
JSON {"schema":"siege-intel/v1","kind":"anomaly_resolution","case_id":"dec7-root","subject":{"src":"172.56.29.139","auth_mode":"password","date":"2026-12-07","asn":"21928","asn_org":"T-MOBILE-AS21928 - T-Mobile USA, Inc., US","prefix":"172.56.28.0/23","rdns":"ue.tmodns.net."},"facts":{"failed_preamble":0,"accepted_count":1,"distinct_users":1,"session_seconds":136,"normal_disconnect":1,"carrier_match":1,"key_bootstrap_match":1,"concurrent_baseline":1,"fresh_host":1,"followon_hostile":0,"baseline_fp_auth":0},"hypotheses":[{"name":"owner-activity","score":10},{"name":"credential-stuffing","score":-4},{"name":"insider","score":1}],"verdict":"owner-activity","confidence":"high","disposition":"baseline","evidence_refs":["src_lines.txt","window.txt","cymru_origin.txt","config_now.txt","hist_keyfp.txt"],"dolphin_constructs":[{"name":"authorized-key-bootstrap","rationale":"session installs a baseline key then disconnects: owner bootstrap signature","evidence_refs":["E4","E5"]},{"name":"failed-preamble-ratio","rationale":"zero failures before success separates owner login from stuffing success","evidence_refs":["E1"]},{"name":"carrier-consistency","rationale":"source ASN matches owner carrier (T-Mobile/Mint)","evidence_refs":["E3"]},{"name":"fresh-host-window","rationale":"first sshd listen <60m before event marks provisioning context","evidence_refs":["E6"]}]}
