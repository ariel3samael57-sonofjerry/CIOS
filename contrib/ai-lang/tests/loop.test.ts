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
import { applyFailureExcerpts } from "../src/loop/ecosystem";
import { defaultStorePath } from "../src/loop/feature_store";
import { defaultExperienceLogPath } from "../src/loop/selfdebug";
import { buildContext, itemKeywords, CONTEXT_BUDGET_CHARS } from "../src/loop/context";
import { fuzzyApply, parseDiff } from "../src/loop/fuzzy_apply";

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

check("context builder: N1 context fits the budget and includes the transpiler (abridged)", () => {
    const n1 = items.find((i) => i.id === "N1") as RoadmapItem;
    const ctx = buildContext(n1, packageRoot());
    if (ctx.chars > CONTEXT_BUDGET_CHARS) throw new Error(`context ${ctx.chars} chars exceeds budget ${CONTEXT_BUDGET_CHARS}`);
    const transpiler = ctx.files.find((f) => f.file === "src/transpiler.ts");
    if (!transpiler) throw new Error("N1 context is missing the transpiler");
    if (transpiler.mode !== "abridged") throw new Error(`expected transpiler abridged, got ${transpiler.mode}`);
    if (!ctx.text.includes("infer")) throw new Error("N1 context does not mention infer");
});

check("context builder: always includes ast, errors, schema + a test excerpt", () => {
    const n1 = items.find((i) => i.id === "N1") as RoadmapItem;
    const ctx = buildContext(n1, packageRoot());
    for (const f of ["src/ast.ts", "src/errors.ts", "src/schema.ts", "tests/smoke.test.ts"]) {
        if (!ctx.files.some((x) => x.file === f)) throw new Error(`context missing ${f}`);
    }
});

check("context builder: a grammar item includes the parser", () => {
    const l1 = items.find((i) => i.id === "L1") as RoadmapItem;
    const ctx = buildContext(l1, packageRoot());
    if (!ctx.files.some((x) => x.file === "src/parser.ts")) throw new Error("L1 context is missing the parser");
    if (ctx.chars > CONTEXT_BUDGET_CHARS) throw new Error(`L1 context ${ctx.chars} exceeds budget`);
});

check("itemKeywords extracts distinctive words", () => {
    const n1 = items.find((i) => i.id === "N1") as RoadmapItem;
    const kw = itemKeywords(n1);
    for (const w of ["infer", "schema", "constrained"]) {
        if (!kw.includes(w)) throw new Error(`missing keyword ${w} (got ${kw.slice(0, 8).join(",")}...)`);
    }
    if (kw.includes("the")) throw new Error("stopwords must be filtered");
});

check("applyFailureExcerpts pulls exact file content around the failing hunk", () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), "ailang-loop-apply-"));
    const fileDir = path.join(dir, "contrib", "ai-lang", "src");
    fs.mkdirSync(fileDir, { recursive: true });
    const lines = Array.from({ length: 150 }, (_, i) => `line ${i + 1}`);
    fs.writeFileSync(path.join(fileDir, "schema.ts"), lines.join("\n"));
    const excerpts = applyFailureExcerpts(
        "error: patch failed: contrib/ai-lang/src/schema.ts:100\nerror: contrib/ai-lang/src/schema.ts: patch does not apply",
        dir
    );
    if (excerpts.length !== 1) throw new Error(`expected 1 excerpt, got ${excerpts.length}`);
    if (excerpts[0].file !== "contrib/ai-lang/src/schema.ts") throw new Error("wrong file: " + excerpts[0].file);
    if (excerpts[0].startLine !== 80) throw new Error(`expected start line 80, got ${excerpts[0].startLine}`);
    if (!excerpts[0].text.includes("line 100")) throw new Error("excerpt does not contain the failing line");
    if (!excerpts[0].text.includes("line 150")) throw new Error("excerpt should extend 80 lines past the failure");
    if (applyFailureExcerpts("error: corrupt patch at line 22", dir).length !== 0) {
        throw new Error("a corrupt-patch error names no file and should yield no excerpts");
    }
});

function fuzzyRepo(files: Record<string, string>): string {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), "ailang-loop-fuzzy-"));
    for (const [rel, content] of Object.entries(files)) {
        const p = path.join(dir, rel);
        fs.mkdirSync(path.dirname(p), { recursive: true });
        fs.writeFileSync(p, content);
    }
    return dir;
}

const FUZZY_FILE = [
    "export class Parser {",
    "    parseProgram(): Program {",
    "        const prog = { imports: [], structs: [] };",
    "        while (this.peek() !== \"EOF\") {",
    "            const t = this.peek();",
    "            if (t === \"IMPORT\") prog.imports.push(1);",
    "            else if (t === \"FN\") prog.structs.push(2);",
    "            else {",
    "                throw new Error(\"unexpected\");",
    "            }",
    "        }",
    "        return prog;",
    "    }",
    "}",
    "",
].join("\n");

check("fuzzyApply tolerates a spurious blank context line (N1 parser case)", () => {
    const repo = fuzzyRepo({ "contrib/ai-lang/src/parser.ts": FUZZY_FILE });
    // The model's hunk has an extra blank line after `}` that the real
    // file does not have — git rejects it; fuzzy must still apply.
    const diff = [
        "diff --git a/contrib/ai-lang/src/parser.ts b/contrib/ai-lang/src/parser.ts",
        "--- a/contrib/ai-lang/src/parser.ts",
        "+++ b/contrib/ai-lang/src/parser.ts",
        "@@ -8,6 +8,7 @@",
        "            }",
        "        }",
        " ",
        "        return prog;",
        "+        // patched",
        "    }",
        "}",
        "",
    ].join("\n");
    const r = fuzzyApply(diff, repo);
    if (!r.ok) throw new Error("fuzzy apply failed: " + r.error);
    const out = fs.readFileSync(path.join(repo, "contrib/ai-lang/src/parser.ts"), "utf-8");
    if (!out.includes("        // patched\n")) throw new Error("addition missing from patched file");
    if (!out.includes("        return prog;\n")) throw new Error("context line lost");
    if (out.includes("\n\n        return prog;")) throw new Error("spurious blank line leaked into the file");
});

check("fuzzyApply ignores wrong hunk counts", () => {
    const repo = fuzzyRepo({ "contrib/ai-lang/src/x.ts": "line one\nline two\nline three\n" });
    const diff = [
        "diff --git a/contrib/ai-lang/src/x.ts b/contrib/ai-lang/src/x.ts",
        "--- a/contrib/ai-lang/src/x.ts",
        "+++ b/contrib/ai-lang/src/x.ts",
        "@@ -1,99 +1,99 @@",
        " line one",
        "-line two",
        "+line TWO",
        " line three",
        "",
    ].join("\n");
    const r = fuzzyApply(diff, repo);
    if (!r.ok) throw new Error("fuzzy apply failed: " + r.error);
    const out = fs.readFileSync(path.join(repo, "contrib/ai-lang/src/x.ts"), "utf-8");
    if (out !== "line one\nline TWO\nline three\n") throw new Error("wrong result: " + JSON.stringify(out));
});

check("fuzzyApply fails cleanly on genuinely non-matching context", () => {
    const repo = fuzzyRepo({ "contrib/ai-lang/src/x.ts": "alpha\nbeta\ngamma\n" });
    const diff = [
        "diff --git a/contrib/ai-lang/src/x.ts b/contrib/ai-lang/src/x.ts",
        "--- a/contrib/ai-lang/src/x.ts",
        "+++ b/contrib/ai-lang/src/x.ts",
        "@@ -1,3 +1,3 @@",
        " alpha",
        "-delta",
        "+DELTA",
        " gamma",
        "",
    ].join("\n");
    const r = fuzzyApply(diff, repo);
    if (r.ok) throw new Error("fuzzy apply should have failed on non-matching context");
    const out = fs.readFileSync(path.join(repo, "contrib/ai-lang/src/x.ts"), "utf-8");
    if (out !== "alpha\nbeta\ngamma\n") throw new Error("failed apply must not modify the file");
});

check("fuzzyApply creates new files and is all-or-nothing", () => {
    const repo = fuzzyRepo({ "contrib/ai-lang/src/good.ts": "keep\nme\n" });
    const diff = [
        "diff --git a/contrib/ai-lang/src/new.ts b/contrib/ai-lang/src/new.ts",
        "--- /dev/null",
        "+++ b/contrib/ai-lang/src/new.ts",
        "@@ -0,0 +1,2 @@",
        "+hello",
        "+world",
        "diff --git a/contrib/ai-lang/src/good.ts b/contrib/ai-lang/src/good.ts",
        "--- a/contrib/ai-lang/src/good.ts",
        "+++ b/contrib/ai-lang/src/good.ts",
        "@@ -1,2 +1,2 @@",
        " keep",
        "-WRONG",
        "+right",
        "",
    ].join("\n");
    const r = fuzzyApply(diff, repo);
    if (r.ok) throw new Error("all-or-nothing: second file must fail the whole patch");
    if (fs.existsSync(path.join(repo, "contrib/ai-lang/src/new.ts"))) {
        throw new Error("failed patch must not create the new file");
    }
    const out = fs.readFileSync(path.join(repo, "contrib/ai-lang/src/good.ts"), "utf-8");
    if (out !== "keep\nme\n") throw new Error("failed patch must not modify the first file");
});

check("parseDiff handles new-file and delete-file headers", () => {
    const files = parseDiff(
        "diff --git a/contrib/ai-lang/src/a.ts b/contrib/ai-lang/src/a.ts\n--- /dev/null\n+++ b/contrib/ai-lang/src/a.ts\n@@ -0,0 +1 @@\n+x\n" +
        "diff --git a/contrib/ai-lang/src/b.ts b/contrib/ai-lang/src/b.ts\n--- a/contrib/ai-lang/src/b.ts\n+++ /dev/null\n@@ -1 +0,0 @@\n-y\n"
    );
    if (files.length !== 2) throw new Error(`expected 2 files, got ${files.length}`);
    if (!files[0].isNew || files[0].file !== "contrib/ai-lang/src/a.ts") throw new Error("new file not parsed");
    if (!files[1].isDelete || files[1].file !== "contrib/ai-lang/src/b.ts") throw new Error("delete not parsed");
});

console.log(`\n${passed} passed, ${failed} failed`);
if (failed > 0) process.exit(1);
