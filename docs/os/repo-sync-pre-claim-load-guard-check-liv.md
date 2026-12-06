# Repo Sync Pre Claim Load Guard Check Liv

<!-- drafted by the CIOS dev queue (job #2380, model tier large); merged on green CI, reported -->
## Design
Repo-sync pre-claim load-guard check activates on December 5 for all job flows. The guard runs immediately before claim or prepare steps inside claim_next and the job-worker path. It evaluates current scheduler load against t3.micro limits and recent outcome statistics before any state change occurs. 

Only additive updates to documentation or workflow files are permitted. No existing files are overwritten or removed. The check references logged job results to decide continuation, favoring paths that have shown higher success rates such as test_vectors over repeated low-yield kinds. 

When the guard blocks a request, the system records the decision without retry loops. This keeps token use minimal and avoids identical failed attempts. Remote scheduler coordination is used rather than local shortcuts to maintain consistency across CI runs. All changes remain inside kernel sources or supporting docs and require green CI status before merge. The approach reduces junk patches by enforcing the load limit at the earliest decision point.
