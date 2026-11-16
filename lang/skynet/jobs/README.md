# Skynet jobs

These programs run on the CIOS EC2 workspace. They are written in Skynet and
use the `fs` stdlib to read inventories and write a plan under `~/cios/out`.
They do not shell out.

## lang_sync.sky

Used by `~/cios/bin/lang-sync.sh`. The shell computes SHA-256 manifests
(Skynet has no hash builtin) and then runs this program. `lang_sync.sky`
compares the current manifest to the last-synced one, decides which language
trees changed, and writes a plan file. The shell runs tests, git, and rclone
from that plan.

See `~/cios/out/lang_sync.md` for the full setup.
