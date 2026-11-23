# Skynet `ai` stdlib (v0.1.1)

This module is part of Skynet v0.1.1. It lets a Skynet program call an
on-demand local LLM. On the CIOS EC2 workspace that binary is `~/cios/bin/llm`.

## Import

```sky
import "ai";
let reply = unwrap(ai.gen("Write a Python function that adds two numbers"));
print(reply);
```

`import "ai"` is a reserved stdlib name (not a file path). The module is
built in the interpreter.

## Functions

All helpers return a `Result` (`Ok` or `Err`). Wrong argument types are
language faults, like the other builtins.

| Call | Result |
| --- | --- |
| `ai.bin()` | `Ok` of the llm CLI path |
| `ai.gen(prompt)` | `Ok` of the model text, or `Err` |
| `ai.gen(prompt, n)` | Same, asking for at most `n` new tokens (capped at 4096) |

The prompt must be a string of at most 16 KiB characters for a local
binary. When the binary is `cios-model` and its current backend is a
remote one (gemini, groq, openrouter, xai — detected by running the
binary with `--backend`), the cap is 60 KiB, because remotes have large
contexts; `cios-model` on a local backend stays at 16 KiB.

## How it runs

`~/cios/bin/llm` starts `llama-cli` for a single prompt and exits. It is
not a resident server, so it does not sit in memory between calls. On this
t3.micro that also means each call pays model-load time, and the model is
too small to be a strong coder. Use it for short drafts only; do not leave
it running next to the paper bot.

Override the binary with `SKYNET_LLM_BIN` (used by tests). Override the
timeout (seconds) with `SKYNET_LLM_TIMEOUT` (default 180, max 600).

## Sandbox

- The child environment is reduced: AWS, GitHub, rclone, SSH, and exchange
  tokens are not passed through. The llm CLI keeps its own `CIOS_LLM_*`,
  `CIOS_LLAMA_*`, and `SKYNET_LLM_*` variables, plus `CIOS_QUEUE_CONFIG`,
  `CIOS_MODEL_USAGE`, and `CIOS_BACKEND_CHAIN` for `cios-model`.
- The prompt is sent on stdin so it does not appear in `ps`.
- This module does not read files. If you want the model to see a file,
  read it with `fs` first (which already refuses secrets and live bot trees)
  and pass the text into `ai.gen`.
