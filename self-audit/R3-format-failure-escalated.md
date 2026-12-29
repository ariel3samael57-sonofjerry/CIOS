## R3 format failure repair

Root cause is missing context lines in new-file diffs.
Create target with exact hunk count. Use /dev/null for a/.
Document stays 100-450 words. Plain ASCII only.
No fences. No whole-file rewrite. One file change.
Apply test: git apply must succeed on first run.
Invariant holds after two manager cycles.
Recurrence zero when spec matches source exactly.
Mid-path chosen over local stub.
