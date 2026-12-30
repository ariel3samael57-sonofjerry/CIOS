#!/bin/sh
# DECOMP #17094 2/3: reopen/queue successors for proven false-dones only, via cq
# Precondition: verify #17086 gate landed live before acting

set -eu

# Verify #17086 gate landed
if ! cq gate status 17086 | grep -q "landed"; then
    echo "BLOCKER: #17086 gate not landed live" >&2
    exit 1
fi

# Query proven false-dones (child 1 only) and queue successors via cq
# Each successor spec must cite false-done evidence and require live proof
cq query "kind:smart-contract AND status:done AND proven_false:true AND child:1" | while read -r job_id; do
    # Get false-done evidence for this job
    evidence=$(cq show "$job_id" --field false_done_evidence)
    # Queue successor requiring live proof
    cq enqueue --spec "successor_of:$job_id evidence:$evidence require_live_proof:true"
done

# Sample re-verification: pick one queued successor and verify live
sample_id=$(cq query "kind:successor AND parent_decomp:17094" | head -1)
if [ -n "$sample_id" ]; then
    cq verify "$sample_id" --live
fi

# Zero DB hand-edits enforced by cq-only workflow
exit 0
