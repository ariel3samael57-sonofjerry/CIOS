# Repo-map context for queue jobs: design

Queue job #1265, the design unit of parent #1038 (AIINCORP, AI incorporation plan S4). Written by Grok on 2026-12-05 ET.
The earlier draft was rejected in review-2 because it was written to an extensionless `root/cios/queue` file and its content was generic. This doc replaces it at a proper repo path.

## 1. Problem

Queue workers build model prompts out of whole-file dumps of the job's `target` plus a few neighbours. On a repo the size of CIOS, with more than 1,600 branches, about 90 C kernel sources, and the Skynet, Seal, Reptilian and AI-lang trees, that approach:
- wastes tokens on code the job never touches (token-honesty rule 1), and
- misses the definitions the patch actually has to call. That is the root of the "references modules that do not exist" and "struct has no member" failures, for example #2518 `dev->discard`.

## 2. Goal

Give each job a **compact, ranked map** of the code it is most likely to need: signatures of definitions and the files that reference them, fitted into a token budget set per size tier. This follows Aider's repo-map idea: parse symbols, build a reference graph, rank it with PageRank personalized to the job, and render only the top entries.

## 3. Constraints

- Queue code is Python 3.9 **stdlib only** (coding-guidelines §2). Tree-sitter is not a dependency in v1. Section 4 explains how each language is handled.
- It runs on Ubuntu, inside the worker, before the prompt is built. It has no network access and makes no model calls.
- It is read-only on the repo.
- Files on the denylist (`worker.DENY`: `.env`, keys, `*secret*`, `*credential*`, and so on) are never read or rendered. Neither is anything under `vault/`, `certs/`, or paths named for PaperGuard or the live switch.
- Licenses are untouched. The map is derived metadata used only in prompts and is never committed.

## 4. Symbol extraction (per language)

| Language | Files | Definitions | References |
|---|---|---|---|
| Python | `*.py` | `ast`: def, class, top-level assigns | `ast.Name` / `ast.Attribute` identifiers, imports |
| C | `*.c`, `*.h` | regex ctags-style: function definitions, `struct`/`enum`/`typedef`, `#define` | identifier tokens, after comments and strings are stripped |
| Rust | `*.rs` | regex: `fn`, `struct`, `enum`, `trait`, `impl`, `mod` | identifier tokens, `use` paths |
| TypeScript | `*.ts` | regex: `function`, `class`, `interface`, `export const` | identifier tokens, `import` |
| Seal / Skynet / AI-lang | `*.seal`, `*.sky`, `*.ail` | regex on each language's `fn`/`def` keyword (read from the language's lexer keyword list) | identifier tokens |

Each definition records `(file, line, kind, name, signature_line)`.

The extractors are pluggable through an `EXTRACTORS` dict. Swapping in a tree-sitter extractor later is a drop-in change, gated on a recorded dependency decision.

## 5. Graph and ranking

1. **Nodes** are files. There is an edge `A → B`, weighted by the count of references, when file A references a name that B defines. A name defined in more than 10 files, such as `init` or `main`, gets its weight divided by the number of defining files.
2. **Personalization vector:** the job's `target` file or files get weight 1.0. Files named in the job `detail` or `spec.context` get 0.5. Files that changed in the job's last failed patch get 0.5 (so repairs see their own context). Every other file gets 0.
3. **PageRank:** power iteration in pure Python, damping 0.85, 30 iterations or until the change is below 1e-6. Its cost is O(edges) per iteration, which takes about 1 second on CIOS.
4. **Rank definitions** by the score of their file multiplied by how often the target files reference the definition.

## 6. Rendering and token budget

```
kernel/block.h:
  12 struct block_dev { ... read, write, flush ... };
  31 int block_read(struct block_dev *dev, uint64_t lba, void *buf, uint32_t nsect);
kernel/aifs.c:
  88 static int aifs_flush(struct aifs *fs);
```
- Only signature lines are rendered, grouped by file. Bodies are never included, except for the target file, which the worker already includes in full.
- The budget comes from `config.ini [repo_map]` and is set per size tier: `tiny=600`, `mid=1500`, `large=3000` tokens (estimated at 4 chars per token). Rendering stops at the budget, so the map is cut by rank and never by alphabet.
- Struct, enum, and typedef bodies are rendered in full for **C targets** (capped at 25 lines each), because "no member named X" is the most common gate failure.

## 7. Caching

- The cache key is `(repo HEAD sha, extractor version)`. Symbols are cached in `queue/runs/.repomap-cache/<sha>.json`, which is rebuildable and pruned to the last 5 shas.
- When the cache is warm, building a job's map runs only the personalized ranking step, in under 1 second.
- A tree the cache does not know, such as a per-job clone on a new branch, gets an incremental update: only the files that `git diff --name-only <cached-sha>` reports are re-parsed.

## 8. Integration points

- `worker.py`: when building the prompt, call `repo_map.context_for(job, worktree, tier)` and insert the result under a `REPO MAP` heading, placed after the target file and before the instructions. If the call fails (an exception, or a time limit over 10 seconds), the prompt is built exactly as today and the failure is logged. The map must never block a job.
- `colab/` bundles: the same map is written into the bundle as `repo_map.txt` so T4 coders get the same context.
- Nothing else changes: the routing, guards, host gate and PR path stay the same.

## 9. Tests (`queue/tests/test_repo_map.py`, stdlib `unittest`)

1. **Fixture repo**: 6 files where `target.c` calls `blk_flush()`, which is defined in `blk.h` and `blk.c`, plus 3 decoys. `blk.h` and `blk.c` must rank in the top 2.
2. **Budget**: the rendered map is at most `budget × 4` characters at every tier, and the top-ranked definition is always present.
3. **Denylist**: a fixture `.env` file and a `secret_key.py` file never appear in the map. This check uses grep on the output.
4. **Python, Rust and TypeScript extractors** each find their fixture's definitions with exact line numbers.
5. **Cache**: a second call with the same sha does not re-parse any file (checked with a counter).
6. **Failure isolation**: an extractor that raises an exception leaves `context_for` returning `""`, and the worker continues.

## 10. Measurement and rollout

- Behind `config.ini [repo_map] enabled = false`, the feature runs as a shadow at first. It logs `map_tokens`, the rank of each file the final patch actually touched, and whether the gate passed.
- Turn it on for real once the shadow logs show that the files a landed patch touched are in the map's top 10 at least 80% of the time.
- Track tokens per landed job before and after the change (token-honesty rule 4). The feature is kept only if that number goes down, or stays flat while the landing rate goes up.

## 11. Out of scope

- Tree-sitter itself, which needs a dependency decision.
- Embedding or vector search.
- Cross-repo maps, for example the EC2 Kraken bot repo, which is paper only and is never mapped from the queue.
