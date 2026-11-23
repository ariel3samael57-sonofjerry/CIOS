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

## cios_dev.sky

The CIOS dev-queue driver, run by `~/cios/queue/worker.py`. In the plan
phase it decomposes every M/L/XL parent job into an ordered chain of S
jobs, picks the next ready S job, and blocks S jobs that need a bigger
model tier than the one configured; in the gen phase it builds the prompt
for the chosen job, calls the model through `ai.gen` (which goes to
`~/cios/bin/cios-model`: local llm, llama-server, or xai), and writes the
raw reply. It does not touch SQLite, git, building, testing, GitHub, or
Drive — the wrapper does those from the plan this file writes. Driven by
`~/cios/queue/runs/current.meta`.

## roadmap_expand.sky

The roadmap expander for the CIOS queue planner. It reads a prompt from
`~/cios/queue/planner-runs/current.meta`, calls `ai.gen` via `cios-model`
(gemini, then groq, then openrouter, then local), and writes the reply.
It does not touch git, the queue, or Drive; the planner Python does that.

Both files were folded in from the live `~/cios/skynet` tree (X1); the
copies here are formatted canonically (`skynet fmt`), which the server
copies are not. Keep the logic in sync when either side changes.
