// Autonomous ecosystem — the AI lang closed loop (merged from Drive 1.1.0, rewired).
//
// The Drive 1.1.0 cycle was discover → implement → ship → os-upgrade
// with no human gate and no safety governor (Adam's explicit choice —
// preserved here: the governor agent stays disabled, safetyLevel stays
// "experimental", human_gate stays false). But its implement step was
// fake (self-debug on a synthetic error with a nonexistent inference
// runtime) and its ship step wrote placeholder artifacts.
//
// The merged cycle is the EVOLUTION loop. One cycle = one roadmap step:
//   1. Read the roadmap (EVOLUTION-ROADMAP.md — the research brief) and
//      pick the next highest-priority pending item per Part H phasing.
//   2. Re-verify the item's cited sources (see verify.ts). Unverifiable
//      sources -> record a skip, end the cycle.
//   3. Implement via the engine (cios-model / llm CLI): the model
//      returns a unified diff, which is validated and applied.
//   4. Gate: `npm run build` + `npm test` (+ Skynet pytest) must pass.
//      One repair retry with the failure fed back; then revert.
//   5. Release: patch version bump + changelog + release manifest.
//   6. Record: a step record (what changed, why, which research
//      motivated it, verification + test evidence) and a state update.
//   7. Commit: one commit per landed step; record-only commits for
//      skips. NEVER git push — releases are local until the Dec 1 plan.
//
// Decision gates: G8 (gradual typing) needs Adam's explicit decision;
// the loop records a decision-gated skip and moves on unless
// evolution/G8-APPROVED.md exists. The OS upgrader from Drive is NOT
// run by this cycle (its outputs are stubbed simulations; see
// os_upgrade.ts).
//
// Usage: node dist/loop/ecosystem.js [--dry-run] [--item ID] [--no-verify]
//   --dry-run   pick the item, verify sources, print the plan; change nothing
//   --item ID   attempt a specific roadmap item instead of the next one
//   --no-verify skip source verification (testing only)
// Env: AI_LOOP_ROOT (package root override), AI_LOOP_STATE_DIR (evolution dir override)

import * as fs from "fs";
import * as path from "path";
import * as cp from "child_process";
import { runScheduledRelease, runReleaseGate, defaultPolicy, bumpPatch } from "./release_runner";
import { rankCandidates, loadCandidates } from "./feature_store";
import { verifySources, VerificationResult } from "./verify";
import { callModel, extractDiff, describeEngine } from "./engine";
import { buildContext, BuiltContext } from "./context";
import { fuzzyApply } from "./fuzzy_apply";
import {
    parseRoadmap, pickNext, loadState, saveState, itemState,
    isDecisionGated, RoadmapItem, EvolutionState, MAX_ATTEMPTS,
} from "./roadmap";

export interface AgentRole {
    name: "observer" | "debugger" | "releaser" | "os-upgrader" | "governor";
    enabled: boolean;
    lastRun?: string;
}

export interface KnowledgeEntry {
    id: string;
    kind: "feature" | "error-pattern" | "hardware" | "release" | "language-change";
    summary: string;
    confidence: number;
    timestamp: string;
    source: string;
}

export interface EcosystemState {
    agents: AgentRole[];
    knowledge: KnowledgeEntry[];
    languageVersion: string;
    safetyLevel: "experimental"; // fixed — no governor override
}

export function packageRoot(): string {
    return process.env.AI_LOOP_ROOT || path.join(__dirname, "..", "..", "..");
}

export function evolutionDir(): string {
    return process.env.AI_LOOP_STATE_DIR || path.join(packageRoot(), "evolution");
}

export function repoRoot(): string {
    return path.join(packageRoot(), "..", "..");
}

function ecosystemStatePath(): string {
    return path.join(evolutionDir(), "ecosystem.json");
}

export function loadEcosystemState(): EcosystemState {
    const p = ecosystemStatePath();
    if (!fs.existsSync(p)) {
        return {
            agents: [
                { name: "observer", enabled: true },
                { name: "debugger", enabled: true },
                { name: "releaser", enabled: true },
                { name: "os-upgrader", enabled: false }, // dormant (see os_upgrade.ts)
                { name: "governor", enabled: false }, // disabled by design
            ],
            knowledge: [],
            languageVersion: currentVersion(),
            safetyLevel: "experimental",
        };
    }
    const s = JSON.parse(fs.readFileSync(p, "utf8")) as EcosystemState;
    s.safetyLevel = "experimental";
    s.agents = s.agents.map((a) => (a.name === "governor" ? { ...a, enabled: false } : a));
    return s;
}

export function saveEcosystemState(state: EcosystemState) {
    state.safetyLevel = "experimental";
    fs.mkdirSync(path.dirname(ecosystemStatePath()), { recursive: true });
    fs.writeFileSync(ecosystemStatePath(), JSON.stringify(state, null, 2));
}

export function addKnowledge(entry: Omit<KnowledgeEntry, "id" | "timestamp">, state: EcosystemState) {
    state.knowledge.push({ ...entry, id: `k-${Date.now()}`, timestamp: new Date().toISOString() });
    if (state.knowledge.length > 500) state.knowledge = state.knowledge.slice(-500);
}

export function currentVersion(): string {
    const pkg = JSON.parse(fs.readFileSync(path.join(packageRoot(), "package.json"), "utf-8")) as { version: string };
    return pkg.version;
}

function git(args: string[], cwd: string): { status: number; output: string } {
    const r = cp.spawnSync("git", args, { cwd, encoding: "utf-8", timeout: 120000 });
    return { status: r.status ?? 1, output: ((r.stdout || "") + (r.stderr || "")).trim() };
}

function gitIsClean(): boolean {
    return git(["status", "--porcelain"], repoRoot()).output === "";
}

/** Files the loop's patches may never touch. */
const DENIED_PATHS = [
    "contrib/ai-lang/EVOLUTION-ROADMAP.md", // the source document
    "contrib/ai-lang/evolution/state.json", // the loop's own bookkeeping
    "contrib/ai-lang/evolution/ecosystem.json",
];

function diffFiles(diff: string): string[] {
    const files: string[] = [];
    for (const m of diff.matchAll(/^diff --git a\/(\S+) b\/(\S+)$/gm)) {
        files.push(m[1]);
    }
    // Also accept --- a/path headers (plain unified diffs without git header).
    if (files.length === 0) {
        for (const m of diff.matchAll(/^--- a\/(\S+)$/gm)) files.push(m[1]);
    }
    return files;
}

function validateDiff(diff: string): string | null {
    const files = diffFiles(diff);
    if (files.length === 0) return "diff contains no file headers";
    for (const f of files) {
        if (!f.startsWith("contrib/ai-lang/")) {
            return `diff touches ${f}, outside contrib/ai-lang/ — the loop only develops AI lang`;
        }
        if (DENIED_PATHS.includes(f)) {
            return `diff touches ${f}, which the loop must not modify`;
        }
    }
    return null;
}

export function buildImplementPrompt(item: RoadmapItem, context: BuiltContext): string {
    return [
        `You are implementing one feature of the ai programming language (statically typed, C-syntax, compiles to TypeScript via aic in contrib/ai-lang/).`,
        ``,
        `IMPORTANT: you cannot run tools, list files, or read files. There is no agentic harness. All the source code you need is included below in this prompt. Do not emit tool calls, bash commands, or requests for files. Reply with ONLY a unified diff.`,
        ``,
        `ROADMAP ITEM ${item.id}: ${item.title} (size ${item.size || "unknown"}, phase ${item.phase})`,
        ``,
        `The need: ${item.need}`,
        ``,
        `How it maps to AI lang: ${item.mapsTo}`,
        ``,
        `Research (verify against these sources; the loop already checked they exist): ${item.research}`,
        ``,
        `Why: ${item.why}`,
        ``,
        `RULES:`,
        `- Keep the change minimal and focused on this item only. Do not refactor unrelated code.`,
        `- If the item is too large for one focused patch, implement the smallest useful first slice that is independently testable and green.`,
        `- Copy context lines EXACTLY from the file contents below — character for character. Do not paraphrase, rename variables, or reconstruct code from memory: a hunk whose context lines differ by even one character will be rejected.`,
        `- Keep each hunk SMALL: at most 3 lines of context above and below each change. Never include a whole file as context.`,
        `- Add tests for the feature in tests/smoke.test.ts (and formatter tests if syntax changes).`,
        `- Update README.md / SPEC.md / grammar.ebnf when the change is user-visible.`,
        `- Do not modify EVOLUTION-ROADMAP.md, evolution/state.json, or anything outside contrib/ai-lang/.`,
        `- Do not modify files marked NOT INCLUDED in the context below — you have not seen them.`,
        `- Do not include secrets, credentials, or network calls to anything but the model's own runtime.`,
        `- The patch must keep \`npm run build\` and \`npm test\` green or it will be rejected.`,
        ``,
        `OUTPUT: reply with ONLY a unified diff in a \`\`\`diff fenced block. Diff paths are relative to the repo root and start with contrib/ai-lang/ (e.g. diff --git a/contrib/ai-lang/src/parser.ts b/contrib/ai-lang/src/parser.ts). No explanation, no prose outside the fence.`,
        ``,
        `SOURCE CONTEXT:`,
        context.text,
    ].join("\n");
}

function buildRepairPrompt(item: RoadmapItem, previousDiff: string, gateOutput: string): string {
    return [
        `The patch below for roadmap item ${item.id} (${item.title}) FAILED the build/test gate. Fix it.`,
        ``,
        `GATE OUTPUT (truncated):`,
        gateOutput.slice(-6000),
        ``,
        `PREVIOUS PATCH:`,
        previousDiff,
        ``,
        `Reply with ONLY a corrected unified diff in a \`\`\`diff fenced block (a complete replacement patch, not a diff of the diff). Paths are relative to the repo root and start with contrib/ai-lang/. No explanation, no prose outside the fence.`,
    ].join("\n");
}

/**
 * Retry prompt for a failed IMPLEMENT attempt (no diff, invalid diff,
 * or unappliable patch). This is NOT the repair prompt: there is no
 * gate failure and no previous patch — the model simply did not
 * produce a usable diff. Each engine call is stateless, so the full
 * task is restated with the failure note up front.
 */
export function buildRetryPrompt(item: RoadmapItem, lastError: string, context: BuiltContext): string {
    return [
        `Your previous reply for roadmap item ${item.id} (${item.title}) could not be used: ${lastError}.`,
        `Try again: reply with ONLY a unified diff in a \`\`\`diff fenced block. No explanation, no prose outside the fence.`,
        ``,
        buildImplementPrompt(item, context),
    ].join("\n");
}

/**
 * Retry prompt for a patch that failed `git apply --check`: the
 * hunk counts are fixed automatically (--recount), so a failure here
 * means the hunk's context lines do not match the file — the model
 * paraphrased or reconstructed code instead of copying it. The exact
 * current content around each failing hunk is included so the model
 * can fix the hunk against the real file. The full source context is
 * NOT re-included (the excerpts replace it); the task is restated
 * compactly.
 */
export function buildApplyRepairPrompt(
    item: RoadmapItem,
    previousDiff: string,
    applyError: string,
    excerpts: { file: string; startLine: number; text: string }[]
): string {
    return [
        `Your patch for roadmap item ${item.id} (${item.title}) FAILED to apply:`,
        ``,
        applyError,
        ``,
        `The hunk counts are not the problem (they are recomputed automatically). The problem is that the hunk's context lines do not match the actual file — you paraphrased or reconstructed code instead of copying it exactly. Fix ONLY the failing hunks: copy the context lines character-for-character from the exact file excerpts below. Keep the rest of the patch as-is.`,
        ``,
        ...excerpts.flatMap((e) => [
            `===== EXACT CONTENT: ${e.file} (lines ${e.startLine}-${e.startLine + e.text.split("\n").length - 1}) =====`,
            e.text,
            ``,
        ]),
        `PREVIOUS PATCH (fix its failing hunks; do not redesign it):`,
        previousDiff,
        ``,
        `Reply with ONLY a corrected unified diff in a \`\`\`diff fenced block (a complete replacement patch, not a diff of the diff). Paths are relative to the repo root and start with contrib/ai-lang/. Keep each hunk SMALL (at most 3 lines of context above and below each change). No explanation, no prose outside the fence.`,
    ].join("\n");
}

interface StepRecord {
    date: string;
    item: string;
    title: string;
    phase: number;
    outcome: "done" | "skipped" | "decision-gated" | "source-unverified" | "gate-failed" | "engine-failed" | "no-diff";
    reason: string;
    research: string;
    verification?: VerificationResult;
    engine?: { bin: string; tier: string; backend: string };
    engineReplies?: { attempt: number; length: number; excerpt: string }[];
    context?: { files: { file: string; mode: string }[]; chars: number };
    /** How the patch was applied: strict git, or the fuzzy fallback. */
    appliedWith?: "git" | "fuzzy";
    commit?: string;
    version?: string;
    gateOutput?: string;
}

function writeStepRecord(record: StepRecord): string {
    const dir = path.join(evolutionDir(), "log");
    fs.mkdirSync(dir, { recursive: true });
    const name = `${record.date.slice(0, 10)}-${record.item}-${record.outcome}.json`;
    const p = path.join(dir, name);
    fs.writeFileSync(p, JSON.stringify(record, null, 2) + "\n");
    return p;
}

function commitAll(message: string): string | null {
    const root = repoRoot();
    const add = git(["add", "contrib/ai-lang"], root);
    if (add.status !== 0) throw new Error(`git add failed: ${add.output}`);
    const commit = git(
        ["-c", "user.name=AI Lang Evolution Loop", "-c", "user.email=loop@cios.local", "commit", "-m", message],
        root
    );
    if (commit.status !== 0) {
        if (/nothing to commit/i.test(commit.output)) return null;
        throw new Error(`git commit failed: ${commit.output}`);
    }
    return git(["rev-parse", "--short", "HEAD"], root).output;
}

function revertPatch(): void {
    const root = repoRoot();
    git(["checkout", "--", "."], root);
    git(["clean", "-fd", "contrib/ai-lang"], root);
}

/**
 * From a `git apply` failure, extract the exact file content around
 * each failing hunk so the repair prompt can show the model the real
 * file. stderr lines look like:
 *   error: patch failed: contrib/ai-lang/src/schema.ts:1
 * The window is asymmetric — 20 lines before, 80 after — because a
 * failing hunk usually needs its forward context: the first N1 repair
 * showed the model lines 1-41 of smoke.test.ts, which end right at
 * parse(), so it kept assuming the first test follows parse() directly
 * (it does not — the projectRoot/tmpDir setup block comes first).
 * Small files (< 100 lines) are included whole. Capped at 3 files /
 * ~6000 chars each.
 */
export function applyFailureExcerpts(
    applyStderr: string,
    repo: string
): { file: string; startLine: number; text: string }[] {
    const excerpts: { file: string; startLine: number; text: string }[] = [];
    const seen = new Set<string>();
    for (const m of applyStderr.matchAll(/patch failed: (\S+?):(\d+)/g)) {
        const file = m[1];
        const line = parseInt(m[2], 10);
        if (seen.has(file) || excerpts.length >= 3) continue;
        seen.add(file);
        const p = path.join(repo, file);
        if (!fs.existsSync(p)) continue;
        const lines = fs.readFileSync(p, "utf-8").split("\n");
        const start = lines.length <= 100 ? 1 : Math.max(1, line - 20);
        const end = lines.length <= 100 ? lines.length : Math.min(lines.length, line + 80);
        const text = lines.slice(start - 1, end).join("\n").slice(0, 6000);
        excerpts.push({ file, startLine: start, text });
    }
    return excerpts;
}

/**
 * Apply a model-produced patch: strict `git apply --recount` first
 * (hunk counts recomputed — models routinely write them wrong), then
 * the fuzzy applier for near-miss context. Returns the method used,
 * or null with a combined error when both fail. The git stderr is
 * returned separately: the apply-repair prompt parses it for the
 * failing files.
 */
function tryApplyPatch(
    diff: string,
    tmpDiff: string
): { method: "git" | "fuzzy" | null; error: string; gitError?: string } {
    // --recount: models routinely write wrong hunk counts;
    // git recomputes them from the hunk bodies instead.
    const check = cp.spawnSync("git", ["apply", "--check", "--recount", tmpDiff], { cwd: repoRoot(), encoding: "utf-8" });
    if (check.status === 0) {
        const apply = cp.spawnSync("git", ["apply", "--recount", tmpDiff], { cwd: repoRoot(), encoding: "utf-8" });
        if (apply.status === 0) return { method: "git", error: "" };
        return { method: null, error: `git apply failed: ${(apply.stderr || "").trim()}` };
    }
    const gitError = (check.stderr || "").trim();
    const fuzzy = fuzzyApply(diff, repoRoot());
    if (fuzzy.ok) return { method: "fuzzy", error: "" };
    return {
        method: null,
        error: `git apply --check failed: ${gitError.split("\n").slice(0, 3).join(" ")}; fuzzy apply failed: ${fuzzy.error}`,
        gitError,
    };
}

export interface CycleOptions {
    dryRun?: boolean;
    itemId?: string;
    noVerify?: boolean;
}

export interface CycleResult {
    log: string[];
    outcome: string;
    item?: string;
    commit?: string | null;
    version?: string;
}

export async function runEcosystemCycle(opts: CycleOptions = {}): Promise<CycleResult> {
    const root = packageRoot();
    const evoDir = evolutionDir();
    const log: string[] = [];
    const say = (s: string) => {
        log.push(s);
        console.log(s);
    };

    const briefPath = path.join(root, "EVOLUTION-ROADMAP.md");
    if (!fs.existsSync(briefPath)) {
        throw new Error(`roadmap not found at ${briefPath} — the loop cannot run without EVOLUTION-ROADMAP.md`);
    }
    const items = parseRoadmap(briefPath);
    const statePath = path.join(evoDir, "state.json");
    const state: EvolutionState = loadState(statePath);
    const eco = loadEcosystemState();

    if (!opts.dryRun && !gitIsClean()) {
        throw new Error(
            "worktree is dirty — the loop refuses to run on uncommitted changes (resolve them first, then re-run)"
        );
    }

    // 1. Pick the next item (or the forced one).
    let item: RoadmapItem | null = null;
    let skippedGated: RoadmapItem[] = [];
    if (opts.itemId) {
        const found = items.find((i) => i.id === opts.itemId);
        if (!found) throw new Error(`roadmap item ${opts.itemId} not found`);
        const gate = isDecisionGated(found.id, evoDir);
        if (gate.gated) {
            say(`G8 gate: ${found.id} is decision-gated — ${gate.reason}. Not implementing.`);
            return { log, outcome: "decision-gated", item: found.id };
        }
        item = found;
    } else {
        const pick = pickNext(items, state, evoDir);
        item = pick.item;
        skippedGated = pick.skippedGated;
    }

    for (const g of skippedGated) {
        const gate = isDecisionGated(g.id, evoDir);
        say(`decision-gated: ${g.id} (${g.title}) — ${gate.reason}. Recording the skip and moving on.`);
        if (!opts.dryRun) {
            writeStepRecord({
                date: new Date().toISOString(),
                item: g.id,
                title: g.title,
                phase: g.phase,
                outcome: "decision-gated",
                reason: gate.reason || "decision-gated",
                research: g.research,
            });
        }
    }

    if (!item) {
        const storeCount = loadCandidates().filter((c) => c.status === "proposed").length;
        say("no pending roadmap items" + (storeCount > 0 ? ` (${storeCount} feature-store candidate(s) available as a future backlog)` : ""));
        return { log, outcome: "no-pending" };
    }

    const st = itemState(state, item.id);
    say(`picked ${item.id} (phase ${item.phase}, size ${item.size || "?"}): ${item.title} [attempt ${st.attempts + 1}/${MAX_ATTEMPTS}]`);

    // 2. Re-verify the cited sources.
    let verification: VerificationResult | undefined;
    if (!opts.noVerify) {
        say(`verifying ${item.id} sources...`);
        verification = await verifySources(item.research);
        for (const c of verification.checks) {
            say(`  ${c.verified ? "OK  " : "FAIL"} [${c.kind}] ${c.citation} — ${c.detail}`);
        }
        say(`verification: ${verification.reason}`);
        if (!verification.passed) {
            const permanent = verification.checks.some(
                (c) => !c.verified && /HTTP 4\d\d/.test(c.detail) && !/HTTP 429/.test(c.detail)
            );
            if (!opts.dryRun) {
                writeStepRecord({
                    date: new Date().toISOString(),
                    item: item.id,
                    title: item.title,
                    phase: item.phase,
                    outcome: "source-unverified",
                    reason: verification.reason,
                    research: item.research,
                    verification,
                });
                const ist = itemState(state, item.id);
                if (permanent) {
                    state.items[item.id] = { ...ist, status: "blocked", lastAttempt: new Date().toISOString(), lastReason: verification.reason };
                    say(`sources permanently unverifiable — ${item.id} marked blocked (needs a human to fix the citation).`);
                } else {
                    state.items[item.id] = { ...ist, lastAttempt: new Date().toISOString(), lastReason: verification.reason };
                    say(`sources unverifiable this cycle (transient) — ${item.id} stays pending for the next cycle.`);
                }
                state.cycles += 1;
                state.lastCycle = new Date().toISOString();
                state.lastItem = item.id;
                saveState(statePath, state);
                const commit = commitAll(`[evolution] cycle: ${item.id} skipped (${verification.reason})`);
                say(`record committed: ${commit || "(nothing to commit)"}`);
            }
            return { log, outcome: "source-unverified", item: item.id };
        }
    }

    if (opts.dryRun) {
        const engine = describeEngine();
        say(`dry-run: would implement ${item.id} with engine ${engine.bin} (tier ${engine.tier}, backend ${engine.backend})`);
        say("dry-run: no model call, no files changed, no commit.");
        return { log, outcome: "dry-run", item: item.id };
    }

    // 3. Implement via the engine.
    const engine = describeEngine();
    say(`engine: ${engine.bin} (tier ${engine.tier}, backend ${engine.backend})`);
    const context = buildContext(item, root);
    const contextSummary = {
        files: context.files.map((f) => ({ file: f.file, mode: f.mode })),
        chars: context.chars,
    };
    say(`context: ${context.chars} chars, ${context.files.map((f) => `${f.file} (${f.mode})`).join(", ")}`);
    const now = new Date().toISOString();
    let diff: string | null = null;
    let lastError = "";
    // Raw replies, kept so an engine failure is diagnosable from the
    // step record alone (the first live cycle failed with "corrupt
    // patch at line 22" and no way to see what the model returned).
    const engineReplies: { attempt: number; length: number; excerpt: string }[] = [];
    // When a patch fails `git apply --check`, the retry is an
    // apply-repair (exact file excerpts), not a fresh implement.
    let applyFailure: { diff: string; error: string } | null = null;
    let appliedWith: "git" | "fuzzy" = "git";
    for (let attempt = 0; attempt < 2; attempt++) {
        try {
            let prompt: string;
            if (attempt === 0) {
                prompt = buildImplementPrompt(item, context);
            } else if (applyFailure) {
                const excerpts = applyFailureExcerpts(applyFailure.error, repoRoot());
                prompt = buildApplyRepairPrompt(item, applyFailure.diff, applyFailure.error, excerpts);
            } else {
                prompt = buildRetryPrompt(item, lastError, context);
            }
            const reply = callModel(prompt, 8192);
            engineReplies.push({ attempt: attempt + 1, length: reply.length, excerpt: reply.slice(0, 2000) });
            say(`engine attempt ${attempt + 1}: reply ${reply.length} chars.`);
            diff = extractDiff(reply);
            if (!diff) {
                lastError = "the reply contained no unified diff";
                say(`engine attempt ${attempt + 1}: no diff in reply; retrying once.`);
                continue;
            }
            const invalid = validateDiff(diff);
            if (invalid) {
                lastError = invalid;
                diff = null;
                say(`engine attempt ${attempt + 1}: invalid diff (${invalid}); retrying once.`);
                continue;
            }
            const tmpDiff = path.join(evoDir, `.cycle-${item.id}.diff`);
            fs.mkdirSync(evoDir, { recursive: true });
            fs.writeFileSync(tmpDiff, diff);
            const applied = tryApplyPatch(diff, tmpDiff);
            fs.unlinkSync(tmpDiff);
            if (applied.method === null) {
                lastError = applied.error;
                if (applied.gitError) applyFailure = { diff, error: applied.gitError };
                say(`engine attempt ${attempt + 1}: ${lastError}; retrying once.`);
                diff = null;
                continue;
            }
            appliedWith = applied.method;
            if (applied.method === "fuzzy") {
                say(`engine attempt ${attempt + 1}: applied with fuzzy matching (near-miss context).`);
            }
            break;
        } catch (e) {
            lastError = String(e);
            say(`engine attempt ${attempt + 1} failed: ${lastError}`);
            diff = null;
        }
    }

    if (!diff) {
        say(`engine could not produce an applicable patch for ${item.id}: ${lastError}`);
        writeStepRecord({
            date: now, item: item.id, title: item.title, phase: item.phase,
            outcome: "engine-failed", reason: lastError, research: item.research,
            verification, engine, engineReplies, context: contextSummary,
        });
        const ist = itemState(state, item.id);
        const attempts = ist.attempts + 1;
        state.items[item.id] = {
            ...ist, attempts, lastAttempt: now, lastReason: lastError,
            status: attempts >= MAX_ATTEMPTS ? "blocked" : "pending",
        };
        state.cycles += 1;
        state.lastCycle = now;
        state.lastItem = item.id;
        saveState(statePath, state);
        const commit = commitAll(`[evolution] cycle: ${item.id} skipped (engine could not produce a patch)`);
        say(`record committed: ${commit || "(nothing to commit)"}`);
        return { log, outcome: "engine-failed", item: item.id };
    }

    // 4. Gate: build + tests (+ Skynet pytest). One repair retry.
    say("gate: npm run build + npm test (+ Skynet pytest)...");
    let gate = runReleaseGate(root);
    if (!gate.ok) {
        say("gate failed; attempting one repair with the failure fed back...");
        revertPatch();
        try {
            const reply = callModel(buildRepairPrompt(item, diff, gate.output), 8192);
            const fixed = extractDiff(reply);
            const invalid = fixed ? validateDiff(fixed) : "no diff in repair reply";
            if (fixed && !invalid) {
                const tmpDiff = path.join(evoDir, `.cycle-${item.id}.diff`);
                fs.writeFileSync(tmpDiff, fixed);
                const applied = tryApplyPatch(fixed, tmpDiff);
                fs.unlinkSync(tmpDiff);
                if (applied.method !== null) {
                    appliedWith = applied.method;
                    diff = fixed;
                    gate = runReleaseGate(root);
                } else {
                    gate = { ok: false, output: gate.output + `\n\nrepair patch did not apply: ${applied.error}` };
                }
            } else {
                gate = { ok: false, output: gate.output + `\n\nrepair failed: ${invalid}` };
            }
        } catch (e) {
            gate = { ok: false, output: gate.output + `\n\nrepair call failed: ${String(e)}` };
        }
    }

    if (!gate.ok) {
        say("gate still failing — reverting the patch and recording the skip.");
        revertPatch();
        writeStepRecord({
            date: now, item: item.id, title: item.title, phase: item.phase,
            outcome: "gate-failed", reason: "build/test gate failed (see gateOutput)", research: item.research,
            verification, engine, context: contextSummary, appliedWith, gateOutput: gate.output.slice(-8000),
        });
        const ist = itemState(state, item.id);
        const attempts = ist.attempts + 1;
        state.items[item.id] = {
            ...ist, attempts, lastAttempt: now, lastReason: "gate failed",
            status: attempts >= MAX_ATTEMPTS ? "blocked" : "pending",
        };
        state.cycles += 1;
        state.lastCycle = now;
        state.lastItem = item.id;
        saveState(statePath, state);
        const commit = commitAll(`[evolution] cycle: ${item.id} skipped (build/test gate failed)`);
        say(`record committed: ${commit || "(nothing to commit)"}`);
        return { log, outcome: "gate-failed", item: item.id };
    }
    say("gate passed.");

    // 5. Release: version bump + changelog + manifest.
    const version = currentVersion();
    const summary = `${item.title} (roadmap ${item.id}; research: ${item.research.slice(0, 120)}...)`;
    const release = await runScheduledRelease({
        policy: { ...defaultPolicy, cadence: "weekly" },
        currentVersion: version,
        stepId: item.id,
        stepTitle: item.title,
        summary,
    });
    if (!release.success) {
        revertPatch();
        say("release refused (policy gate) — reverted.");
        return { log, outcome: "gate-failed", item: item.id };
    }
    say(`released ${release.version}.`);

    // 6. Record + commit (one commit per step).
    addKnowledge(
        { kind: "language-change", summary: `${item.id}: ${item.title} (shipped ${release.version})`, confidence: 1, source: "evolution" },
        eco
    );
    eco.languageVersion = release.version;
    const now2 = new Date().toISOString();
    eco.agents.forEach((a) => {
        if (a.enabled) a.lastRun = now2;
    });
    saveEcosystemState(eco);

    const commitMsg = `[evolution] ${item.id}: ${item.title}\n\n${item.need}\n\nResearch: ${item.research}\nMaps to: ${item.mapsTo}\n\nRelease ${release.version}. Gate: npm run build + npm test + Skynet pytest green.`;
    const commit = commitAll(commitMsg);
    writeStepRecord({
        date: now, item: item.id, title: item.title, phase: item.phase,
        outcome: "done", reason: `landed and released as ${release.version}`, research: item.research,
        verification, engine, context: contextSummary, appliedWith, commit: commit || undefined, version: release.version,
        gateOutput: gate.output.slice(-2000),
    });
    // The record itself must be in the commit: amend-free approach —
    // the record was written after the commit, so commit it with the state.
    const ist = itemState(state, item.id);
    state.items[item.id] = { ...ist, status: "done", attempts: ist.attempts + 1, lastAttempt: now, commit: commit || undefined, doneAt: now };
    state.cycles += 1;
    state.lastCycle = now;
    state.lastItem = item.id;
    saveState(statePath, state);
    const recordCommit = commitAll(`[evolution] record: ${item.id} step record + state`);
    say(`step committed: ${commit}; record committed: ${recordCommit || "(nothing to commit)"}`);
    say(`done: ${item.id} shipped as ${release.version}.`);
    return { log, outcome: "done", item: item.id, commit, version: release.version };
}

if (require.main === module) {
    const args = process.argv.slice(2);
    const opts: CycleOptions = {
        dryRun: args.includes("--dry-run"),
        noVerify: args.includes("--no-verify"),
    };
    const itemArg = args.find((a) => a.startsWith("--item="));
    if (itemArg) opts.itemId = itemArg.split("=", 2)[1];
    runEcosystemCycle(opts)
        .then((r) => {
            console.log(`Closed loop cycle: ${r.outcome}${r.item ? ` (${r.item})` : ""}`);
        })
        .catch((e) => {
            console.error(`Closed loop cycle failed: ${String(e)}`);
            process.exit(1);
        });
}
