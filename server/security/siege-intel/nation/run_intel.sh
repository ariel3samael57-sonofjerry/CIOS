#!/bin/bash
# SEAL SIEGE Nation-State Threat Defense — daily intel ingestion + dossiers.
# gatherer (public sources + telemetry extracts) -> Seal dossier builder.
set -euo pipefail
cd /root/cios/security/siege-intel/nation
mkdir -p /root/cios/state/nation-threat
exec >> /root/cios/state/nation-threat/intel.log 2>&1
echo "=== nation intel $(date -u +%FT%TZ) ==="
python3 gather_nation.py
python3 /root/cios/repo/contrib/seal/sealc.py check nation_dossiers.seal
python3 /root/cios/repo/contrib/seal/sealc.py run nation_dossiers.seal
echo "=== nation intel complete $(date -u +%FT%TZ) ==="
