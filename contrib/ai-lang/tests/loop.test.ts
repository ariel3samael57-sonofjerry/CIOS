// Tests for the closed-loop evolution machinery (src/loop/*).
// Offline only: no model calls, no network, no repo writes — temp dirs
// under os.tmpdir() for state/marker tests.
import * as fs from "fs";
import * as os from "os";
import * as path from "path";
import {
    parseRoadmap, pickNext, loadState, saveState, isDecisionGated,
    orderedIds, EvolutionState, RoadmapItem,
} from "../src/loop/roadmap";
import { splitCitations, workNameOf, titleMatchesName } from "../src/loop/verify";
import { extractDiff } from "../src/loop/engine";
import { bumpPatch } from "../src/loop/release_runner";
import { packageRoot } from "../src/loop/ecosystem";
import { defaultStorePath } from "../src/loop/feature_store";
import { defaultExperienceLogPath } from "../src/loop/selfdebug";

let passed = 0;
let failed = 0;

function check(name: string, fn: () => void) {
    try {
        fn();
        console.log(`PASS ${name}`);
        passed++;
    } catch (e) {
        console.error(`FAIL ${name}: ${(e as Error).message}`);
        failed++;
    }
}

const briefPath = path.join(__dirname, "..", "..", "EVOLUTION-ROADMAP.md");
const items = parseRoadmap(briefPath);
const tmpEvo = fs.mkdtempSync(path.join(os.tmpdir(), "ailang-loop-test-"));

function freshState(): EvolutionState {
    return { version: 1, items: {}, cycles: 0 };
}

function stateWith(ids: string[], status: "done" | "blocked"): EvolutionState {
    const s = freshState();
    for (const id of ids) s.items[id] = { status, attempts: status === "done" ? 1 : 0 };
    return s;
}

const PHASE0 = ["A1", "A2", "A3", "A4", "A5"];

check("roadmap parses 49 items (44 brief + 5 Phase 0)", () => {
    if (items.length !== 49) throw new Error(`expected 49, got ${items.length}`);
    const byPrefix: Record<string, number> = {};
    for (const i of items) byPrefix[i.id[0]] = (byPrefix[i.id[0]] || 0) + 1;
    const expect: Record<string, number> = { A: 5, N: 15, L: 7, I: 6, M: 6, G: 10 };
    for (const [p, n] of Object.entries(expect)) {
        if (byPrefix[p] !== n) throw new Error(`prefix ${p}: expected ${n}, got ${byPrefix[p] || 0}`);
    }
});

check("every brief item has research, size, maps-to, and a need", () => {
    const brief = items.filter((i) => i.part !== "0");
    for (const i of brief) {
        if (!i.research) throw new Error(`${i.id} has no research/source`);
        if (!i.size) throw new Error(`${i.id} has no size`);
        if (!i.mapsTo) throw new Error(`${i.id} has no maps-to`);
        if (!i.need) throw new Error(`${i.id} has no need/problem`);
    }
});

check("order table covers every item exactly once", () => {
    const order = orderedIds();
    if (order.length !== 49) throw new Error(`order table has ${order.length} entries, expected 49`);
    const seen = new Set<string>();
    for (const id of order) {
        if (seen.has(id)) throw new Error(`duplicate ${id} in order table`);
        seen.add(id);
    }
    for (const i of items) {
        if (!seen.has(i.id)) throw new Error(`${i.id} missing from order table`);
    }
});

check("N1 is the first item after Phase 0 is done", () => {
    const pick = pickNext(items, stateWith(PHASE0, "done"), tmpEvo);
    if (!pick.item || pick.item.id !== "N1") {
        throw new Error(`expected N1, got ${pick.item ? pick.item.id : "null"}`);
    }
    if (!pick.item.title.includes("Constrained")) throw new Error("N1 title mismatch: " + pick.item.title);
});

check("fresh state starts at A1 (Phase 0 first)", () => {
    const pick = pickNext(items, freshState(), tmpEvo);
    if (!pick.item || pick.item.id !== "A1") throw new Error(`expected A1, got ${pick.item ? pick.item.id : "null"}`);
});

check("blocked items are skipped (N1 blocked -> N3)", () => {
    const s = stateWith(PHASE0, "done");
    s.items["N1"] = { status: "blocked", attempts: 3 };
    const pick = pickNext(items, s, tmpEvo);
    if (!pick.item || pick.item.id !== "N3") throw new Error(`expected N3, got ${pick.item ? pick.item.id : "null"}`);
});

check("G8 is decision-gated without the marker", () => {
    const gate = isDecisionGated("G8", tmpEvo);
    if (!gate.gated) throw new Error("G8 should be gated without G8-APPROVED.md");
    if (!gate.reason || !gate.reason.includes("Adam")) throw new Error("gate reason should name Adam's decision");
});

check("G8 is ungated when the approval marker exists", () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), "ailang-loop-g8-"));
    fs.writeFileSync(path.join(dir, "G8-APPROVED.md"), "# G8 approved by Adam\n");
    const gate = isDecisionGated("G8", dir);
    if (gate.gated) throw new Error("G8 should be ungated with the marker present");
});

check("pickNext never returns G8 while it is gated", () => {
    const allButG8 = items.filter((i) => i.id !== "G8").map((i) => i.id);
    const pick = pickNext(items, stateWith(allButG8, "done"), tmpEvo);
    if (pick.item !== null) throw new Error(`expected null, got ${pick.item.id}`);
    if (pick.skippedGated.length !== 1 || pick.skippedGated[0].id !== "G8") {
        throw new Error("G8 should be reported in skippedGated");
    }
});

check("pickNext can return G8 once the marker exists", () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), "ailang-loop-g8b-"));
    fs.writeFileSync(path.join(dir, "G8-APPROVED.md"), "# approved\n");
    const allButG8 = items.filter((i) => i.id !== "G8").map((i) => i.id);
    const pick = pickNext(items, stateWith(allButG8, "done"), dir);
    if (!pick.item || pick.item.id !== "G8") throw new Error(`expected G8, got ${pick.item ? pick.item.id : "null"}`);
});

check("all-done state -> pickNext null (no pending items)", () => {
    const pick = pickNext(items, stateWith(items.map((i) => i.id), "done"), tmpEvo);
    if (pick.item !== null) throw new Error(`expected null, got ${pick.item.id}`);
    if (pick.skippedGated.length !== 0) throw new Error("expected no gated skips when all done");
});

check("state round-trips through save/load", () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), "ailang-loop-state-"));
    const p = path.join(dir, "state.json");
    const s = stateWith(["A1", "A2"], "done");
    s.cycles = 2;
    saveState(p, s);
    const loaded = loadState(p);
    if (loaded.cycles !== 2 || loaded.items["A1"].status !== "done") throw new Error("state did not round-trip");
    const missing = loadState(path.join(dir, "nope.json"));
    if (missing.cycles !== 0 || Object.keys(missing.items).length !== 0) throw new Error("missing state should be fresh");
});

check("splitCitations splits on semicolons, keeps arXiv ids", () => {
    const parts = splitCitations("LMQL (arXiv:2212.06094, PLDI '23); Guidance (Microsoft); Outlines (arXiv:2307.09702)");
    if (parts.length !== 3) throw new Error(`expected 3 citations, got ${parts.length}: ${JSON.stringify(parts)}`);
    if (!parts[0].includes("arXiv:2212.06094")) throw new Error("first citation lost its arXiv id");
});

check("splitCitations does not split on semicolons inside parens", () => {
    const parts = splitCitations("structured concurrency (Sústrik, 2016; Smith, 2018; Trio nurseries); Pony reference capabilities (Clebsch et al., 2015)");
    if (parts.length !== 2) throw new Error(`expected 2 citations, got ${parts.length}: ${JSON.stringify(parts)}`);
    if (!parts[0].includes("Trio nurseries")) throw new Error("parenthetical content was split apart");
});

check("workNameOf extracts the cited work's name", () => {
    if (workNameOf("Guidance (Microsoft) — token-level control with `select`/`gen` constraints") !== "Guidance") {
        throw new Error("Guidance name extraction failed: " + workNameOf("Guidance (Microsoft) — token-level control"));
    }
    if (workNameOf("Communicating Sequential Processes (Hoare, 1978, CACM)") !== "Communicating Sequential Processes") {
        throw new Error("CSP name extraction failed");
    }
    if (workNameOf("TypeScript — gradual typing at scale") !== "TypeScript") throw new Error("TypeScript name extraction failed");
});

check("titleMatchesName rejects incidental-word matches (jet-select regression)", () => {
    // The first dry-run "verified" Microsoft Guidance against this
    // 1983 paper because the query matched on the word "select".
    if (titleMatchesName("Accommodation of practical constraints by a linear programming jet select", "Guidance")) {
        throw new Error("jet-select paper must not match Guidance");
    }
    if (!titleMatchesName("Communicating sequential processes", "Communicating Sequential Processes")) {
        throw new Error("Hoare's paper must match its own name");
    }
    if (!titleMatchesName("Prompting Is Programming: A Query Language for Large Language Models", "Prompting Is Programming")) {
        throw new Error("full-name substring must match");
    }
    if (titleMatchesName("Prompting Is Programming: A Query Language for Large Language Models", "LMQL")) {
        throw new Error("LMQL is not in the title and must not match by name");
    }
    // Second dry-run false positive: Open Library matched Guidance
    // against a counseling textbook that merely contains the word.
    if (titleMatchesName("Introduction to counseling and guidance", "Guidance")) {
        throw new Error("counseling textbook must not match Microsoft Guidance");
    }
    if (!titleMatchesName("TypeScript: A Practical Guide", "TypeScript")) {
        throw new Error("a title starting with the single-word name must match");
    }
});

check("extractDiff pulls a fenced diff, rejects prose-only replies", () => {
    const diff = "diff --git a/contrib/ai-lang/src/x.ts b/contrib/ai-lang/src/x.ts\n--- a/contrib/ai-lang/src/x.ts\n+++ b/contrib/ai-lang/src/x.ts\n@@ -1 +1 @@\n-old\n+new\n";
    const fenced = extractDiff("Here is the change:\n```diff\n" + diff + "```\nDone.");
    if (!fenced || !fenced.includes("diff --git")) throw new Error("fenced diff not extracted");
    const plain = extractDiff(diff);
    if (!plain || !plain.includes("diff --git")) throw new Error("plain diff not extracted");
    if (extractDiff("I cannot do this because reasons.") !== null) throw new Error("prose-only reply should yield null");
    const plainUnified = "--- a/contrib/ai-lang/src/x.ts\n+++ b/contrib/ai-lang/src/x.ts\n@@ -1 +1 @@\n-old\n+new\n";
    if (!extractDiff(plainUnified)) throw new Error("plain unified diff (--- a/...) not extracted");
    const unclosed = extractDiff("```diff\n" + diff);
    if (!unclosed || !unclosed.includes("diff --git")) throw new Error("unclosed fence should still yield the diff content");
});

check("bumpPatch increments the patch version", () => {
    if (bumpPatch("1.1.0") !== "1.1.1") throw new Error("1.1.0 -> " + bumpPatch("1.1.0"));
    if (bumpPatch("0.1.1") !== "0.1.2") throw new Error("0.1.1 -> " + bumpPatch("0.1.1"));
});

check("loop path helpers resolve to the package root (not dist/)", () => {
    const root = packageRoot();
    if (!fs.existsSync(path.join(root, "package.json"))) throw new Error("packageRoot() has no package.json: " + root);
    if (!fs.existsSync(path.join(root, "EVOLUTION-ROADMAP.md"))) throw new Error("packageRoot() has no EVOLUTION-ROADMAP.md: " + root);
    if (!defaultStorePath().startsWith(root)) throw new Error("feature store path outside package root: " + defaultStorePath());
    if (!defaultExperienceLogPath().startsWith(root)) throw new Error("experience log path outside package root: " + defaultExperienceLogPath());
});

check("N1 research cites LMQL, Outlines, SGLang arXiv ids", () => {
    const n1 = items.find((i) => i.id === "N1") as RoadmapItem;
    for (const id of ["2212.06094", "2307.09702", "2312.07104"]) {
        if (!n1.research.includes(id)) throw new Error(`N1 research missing arXiv:${id}`);
    }
});

console.log(`\n${passed} passed, ${failed} failed`);
if (failed > 0) process.exit(1);
