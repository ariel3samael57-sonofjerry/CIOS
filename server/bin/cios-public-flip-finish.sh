#!/bin/bash
# Finish the public flip + hardening for ariel3samael57-sonofjerry/CIOS.
# Prerequisite: fine-grained PAT has Administration: Read and write.
# Adam approved the flip 2026-12-02 12:08 EST (gitleaks clean).
set -u
REPO=ariel3samael57-sonofjerry/CIOS
echo "== visibility before =="
gh api repos/$REPO --jq .visibility
echo "== flip to public =="
gh api -X PATCH repos/$REPO -f visibility=public --jq "{visibility,private}" || { echo "FLIP FAILED (token Administration permission?)"; exit 1; }
echo "== secret scanning + push protection =="
gh api -X PATCH repos/$REPO --input - <<JSON
{"security_and_analysis":{"secret_scanning":{"status":"enabled"},"secret_scanning_push_protection":{"status":"enabled"}}}
JSON
echo "== branch protection main =="
gh api -X PUT repos/$REPO/branches/main/protection --input - <<JSON
{"required_status_checks":{"strict":false,"contexts":["x86_smoke","Solidity templates (solc)","static","uefi_image"]},"enforce_admins":false,"required_pull_request_reviews":{"required_approving_review_count":0,"dismiss_stale_reviews":false,"require_code_owner_reviews":false},"restrictions":null,"allow_force_pushes":false,"allow_deletions":false,"required_conversation_resolution":false}
JSON
echo "== verify =="
gh api repos/$REPO --jq "{visibility,security_and_analysis}"
gh api repos/$REPO/branches/main/protection --jq "{required_status_checks,allow_force_pushes,allow_deletions,enforce_admins}" 2>&1 | head -5
echo "== recent runs =="
gh api "repos/$REPO/actions/runs?per_page=3" --jq ".workflow_runs[]|{id,status,conclusion,created_at,head_branch}"
