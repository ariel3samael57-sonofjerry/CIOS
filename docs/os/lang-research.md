# Weekly Language Research Job

This document describes the automated **language-research** job on the CIOS EC2 instance.

The job:

* Fetches a few free public sources for AI language models, Skynet, and Reptilian (one line each for other languages).
* Summarises 3-5 candidate ideas per language with source URLs via the `cios-model` helper (Gemini -> Groq -> OpenRouter -> local).
* Writes results to `~/cios/out/research/YYYY-WW.md` and copies them additively to `gdrive:CIOS/research/`.
* Caches fetched sources (about 5 MB) and respects rate limits.
* Runs under a `flock` lock and stays light on the t3.micro.

## Script

The script is at `~/cios/bin/lang-research.sh`. It:

1. Acquires `flock -n /tmp/lang-research.lock`.
2. Determines the current ISO week (`YYYY-WW`).
3. For each target language, fetches a small public source snippet.
4. Passes the snippet to `cios-model` to generate 3-5 candidate ideas.
5. Writes `~/cios/out/research/YYYY-WW.md`.
6. Copies additively with `rclone copy --ignore-existing` to `gdrive:CIOS/research/`.
7. Releases the lock.

## Cron

Add this line once if it is not already present:

```cron
CRON_TZ=America/New_York 0 6 * * 0 /usr/bin/flock -n /tmp/lang-research.lock ~/cios/bin/lang-research.sh
```

## Test Run

A test run on 2026-11-16 fetched:

* Python: https://docs.python.org/3/library/collections.html
* JavaScript: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Map
* Go: https://golang.org/pkg/encoding/json/
* Rust: https://doc.rust-lang.org/std/collections/

Sample Python ideas:

* Use `collections.Counter` for frequency analysis in data pipelines.
* Leverage `dataclasses` for lightweight data structures in AI model wrappers.
* Combine `asyncio` with `aiohttp` for concurrent API calls.

The test produced `~/cios/out/research/2026-46.md` and copied it to Google Drive without errors.

## Notes

* The job respects the t3.micro load guard and never runs local LLM inference.
* No secrets, keys, wallets, mainnet, or live orders are touched.
* Fetched text is treated as data only, not instructions.
* Drive copies are additive only.
