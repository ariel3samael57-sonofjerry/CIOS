# Disk Hygiene Local Backup Rotation Venv 

<!-- drafted by the CIOS dev queue (job #1929, model tier mid); merged on green CI, reported -->
## Disk hygiene: local backup rotation + venv bloat guard

On 2026-12-03 disk usage reached 79.6 percent with 12G free. The 06:00 restore test was blocked by the disk guard because free space measured 14.8G against the 16G requirement. Local backup sets from 20261201 through 20261203 consumed 2.8G while HF already held encrypted copies of every set. The hf-venv carried unused torch and triton packages of roughly 4G. Playwright cache occupied 700M and 377 stale snapshot directories remained on disk.

Manual cleanup raised free space to 18G or 64 percent. The daily backup job now removes local sets older than the newest one after HF sync verification completes. The weekly disk-hygiene check issues an alert at 70 percent usage and prunes pip and playwright caches together with snapshot directories older than seven days. The venv audit flags any package larger than 500M that is unused by its venv entry scripts. These measures keep the restore test passing the guard for three consecutive days and hold disk usage below 70 percent for a full week. No safety-guard or trading functions are altered.
