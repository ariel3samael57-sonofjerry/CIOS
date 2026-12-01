import * as cp from "child_process";
import * as fs from "fs";
import * as os from "os";
import * as path from "path";

/**
 * The loop's implementation engine: what writes the code.
 *
 * The 1.1.0 Drive code called `inferRuntime`, a declared-but-never-
 * implemented function — the shipped loop could not write any code at
 * all. The merged loop instead shells out to the CIOS model CLIs that
 * already exist on the box, the same ones the dev queue uses:
 *
 *   1. ~/cios/bin/cios-model (preferred) — pluggable remote backends
 *      (gemini → groq → openrouter → local fallback chain, with
 *      per-day counters and backoff). `--tier` reports the active tier.
 *   2. ~/cios/bin/llm (fallback) — local llama.cpp, SmolLM2-360M,
 *      2048 ctx, max 1024 predicted tokens. Tiny: fine for short
 *      patches, not for M-size features.
 *
 * Override with AI_LOOP_MODEL_BIN. The engine never sees credentials:
 * cios-model reads its keys from chmod-600 files itself, and the loop
 * passes only the prompt (stdin), never keys or env.
 */

export interface EngineInfo {
    bin: string;
    tier: string;
    backend: string;
}

export function defaultModelBin(): string {
    const env = process.env.AI_LOOP_MODEL_BIN;
    if (env && fs.existsSync(env)) return env;
    const ciosModel = path.join(os.homedir(), "cios", "bin", "cios-model");
    if (fs.existsSync(ciosModel)) return ciosModel;
    const llm = path.join(os.homedir(), "cios", "bin", "llm");
    if (fs.existsSync(llm)) return llm;
    throw new Error(
        "no model CLI found: set AI_LOOP_MODEL_BIN, or install ~/cios/bin/cios-model (preferred) or ~/cios/bin/llm"
    );
}

/** Report which engine would be used (no model call). */
export function describeEngine(bin?: string): EngineInfo {
    const b = bin || defaultModelBin();
    const run = (args: string[]): string => {
        try {
            const r = cp.spawnSync(b, args, { encoding: "utf-8", timeout: 30000 });
            return (r.stdout || "").trim();
        } catch {
            return "";
        }
    };
    // cios-model supports --tier/--backend; llm does not (empty = unknown).
    const tier = run(["--tier"]) || "unknown";
    const backend = run(["--backend"]) || path.basename(b);
    return { bin: b, tier, backend };
}

/**
 * Call the model with a prompt; returns the reply text.
 * `maxTokens` caps the reply length (remote backends accept large
 * values; the local llm CLI caps at 1024 itself).
 */
export function callModel(prompt: string, maxTokens = 8192, timeoutMs = 600000): string {
    const bin = defaultModelBin();
    const r = cp.spawnSync(bin, ["-n", String(maxTokens)], {
        input: prompt,
        encoding: "utf-8",
        timeout: timeoutMs,
        maxBuffer: 64 * 1024 * 1024,
    });
    if (r.error) {
        throw new Error(`model engine failed to run (${bin}): ${r.error.message}`);
    }
    if (r.status !== 0) {
        const err = (r.stderr || "").trim().split("\n").slice(-3).join(" ");
        throw new Error(`model engine exited ${r.status}: ${err || "(no stderr)"}`);
    }
    const out = (r.stdout || "").trim();
    if (!out) throw new Error("model engine returned an empty reply");
    return out;
}

/**
 * Extract a unified diff from model output: prefer a ```diff fenced
 * block, else treat the whole reply as the diff if it looks like one.
 * An unclosed fence (truncated reply) still yields the content after
 * the fence — it will fail `git apply --check` with a useful error
 * instead of being reported as "no diff". Returns null when no diff
 * can be found.
 */
export function extractDiff(reply: string): string | null {
    const fence = /```diff\s*\n([\s\S]*?)\n?```/.exec(reply);
    if (fence) return fence[1].trim() + "\n";
    const unclosed = /```diff\s*\n([\s\S]*)$/.exec(reply.trim());
    if (unclosed && /^(diff --git |--- )/m.test(unclosed[1])) return unclosed[1].trim() + "\n";
    const trimmed = reply.trim();
    if (/^(diff --git |--- )/m.test(trimmed)) {
        return trimmed + "\n";
    }
    return null;
}
