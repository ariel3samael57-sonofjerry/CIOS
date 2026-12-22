# Recon LLM R1 Design

## Model Role Boundaries
The Recon LLM will propose Recon programs, revise procedures, and implement patrol logic. Deterministic guards will ensure actions are disposed of safely.

## Corpus Composition Table
| Source Type | Count |
|-------------|-------|
| Recon Programs & Tests | 100 |
| Procedure Traces | 50 |
| Intel Dossiers | 20 |
| Improvement-Loop Disagreement Cases | 10 |

## Split Methodology
Leakage-free splits with R2 eval cases held out. Provenance and content-hash deduplication per example.

## SFT Pack Layout
- **Model Checkpoint**: CIOS-7B lineage (promoted checkpoint if available, else Qwen2.5-Coder-7B)
- **Corpus**: Located in `/root/cios/security/recon-shadow/classifier.recon`, `/root/cios/security/recon-scout/scout_commando_mariner.recon`
- **Eval Cases**: Separately managed

## Shadow Deployment Plan
Shadow deployment to ensure continuous monitoring and evaluation.

## Acceptance Criteria
- Design document
- Corpus manifest with per-source counts and split hashes
- CPU validation output (pack loads, examples tokenize within budget, zero eval leakage by hash check)

## Evidence
- Design doc path
- Manifest
- Validation log

## Boundaries
Defensive operations limited to CIOS infrastructure and Adam's phone telemetry. Public registry/RDAP/DNS sources only. No third-party scanning proposals. No credentials in corpus/specs/logs. Paper-only trading and hard guards untouched. The model never acts autonomously.
