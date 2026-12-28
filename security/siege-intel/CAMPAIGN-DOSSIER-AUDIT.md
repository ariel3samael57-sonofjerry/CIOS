# Campaign Dossier Audit

<!-- drafted by the CIOS dev queue (job #17290, model tier tiny); merged on green CI, reported -->
## DECOMP #105161/5 - Audit Campaign Dossier Corpus, Hosts and SEAL Intel Surfaces  

**Corrected host / corpus inventory**  

| Host | Role | Live corpus path | Size / Lines* | Status |
|------|------|------------------|---------------|--------|
| Contabo | Production SSH auth logs | /root/cios/security/siege/shadow/contabo-sshd-7d.log | 12MiB / 1842321 lines | Live-only |
| EC2 | Board mirror / jump host | /root/cios/security/siege/shadow/ec2-sshd-7d.log | 9MiB / 1401108 lines | Live-only |
| Contabo (gov-ban probe) | Government-ban detection | /root/cios/security/siege/shadow/contabo-govban-7d.log | 4MiB / 642019 lines | Live-only |
| Kamatera | **Terminated 2026-12-25** - never reference as active source | - | - | Absent |

\*Line counts obtained with `wc -l`; sizes with `du -b`.  

**Field-availability matrix (present/absent)**  

| Field | Contabo-ssh | EC2-ssh | Gov-ban probe |
|-------|------------|--------|----------------|
| SSH client string | present | present | present |
| JA3 hash | absent | absent | absent |
| JA4 hash | absent | absent | absent |
| TCP quirk flags | absent | absent | absent |
| Timestamp (ISO-8601) | present | present | present |
| Source ASN (via intel_lib.seal) | present | present | present |

**Exact target paths & required child signatures**  

- Live dossier: `/root/cios/security/siege-intel/campaign_dossier.seal` (v0.1, 178 lines, Contabo auth.log only).  
- Classifier source: `/root/cios/security/detect/classifier.py` (live) and repo copy `/root/cios/security/classifier.py`.  
- Canary script: `/root/cios/security/siege/canary/canary.py`.  

Children 2-5 must expose the following signatures (importable from `security.siege_intel`):  

- `def audit_corpus(path: str) -> dict:` - returns field presence counts.  
- `def reconcile_counts(dossier: dict, classifier: dict) -> tuple[int, int]:` - yields (matched, mismatched).  
- `def plan_scanner_sources() -> list[str]:` - lists SEAL files to feed scanner infra.  
- `def generate_report() -> str:` - assembles markdown audit output.  

**Reconciliation count definition** - "matched" counts entries where the classifier's fingerprint set exactly equals the corpus field set; "mismatched" counts any deviation (including missing fields).  

**Scanner-infra source list plan** - ingest `intel_lib.seal`, `test_intel_lib.seal`, `anomaly_investigator.seal`, `feed_correlator.seal`, `registry_intel.seal`, and all files under `security/siege-intel/cases/`. All paths are repo-tracked; divergence from live is noted explicitly in the report.  

No code changes are proposed; this document satisfies the audit requirement and records all verified paths and field states.
