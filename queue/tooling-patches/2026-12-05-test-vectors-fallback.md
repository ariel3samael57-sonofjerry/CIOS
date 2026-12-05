## Test Vectors Harness Gap Fix

Root cause analysis for failed jobs 143 163 205: h_test_vectors in worker.py only handles specs with function plus reference in REFS using ip_checksum path. Any target ending in .c with unit but no function or reference raises Junk immediately. cq.py decomposition always emits kind test_vectors for vectors units and sets empty context so gather supplies no source. Result is zero successes for this class.

Canonical changes required on server: worker.py h_test_vectors must delegate .c targets without function or reference to h_patch while leaving harness path untouched. generation_detail must append STRICT_DIFF_ONLY for those jobs. cq.py must map vectors units with .c targets to kind test and populate spec.context with unit sources only when no registered harness exists.

Apply steps for lead: place patch in queue/tooling-patches then run git apply on server files followed by queue worker restart. No mainnet or secrets touched.

Regression checklist: confirm job 1 ip_checksum still uses harness path unchanged; jobs 143 163 205 and also-affected 186 1576 1693 1861 2027 now reach h_patch with source context supplied; no other harness pairs altered.
