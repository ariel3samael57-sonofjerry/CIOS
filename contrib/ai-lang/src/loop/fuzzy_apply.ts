// Fuzzy patch application (X1-AI): a fallback when `git apply`
// rejects a model-produced diff.
//
// The mid-tier engine writes near-miss diffs: hunk counts wrong
// (--recount fixes that), and context lines that differ by a single
// blank line or a paraphrased line. The second live N1 attempt failed
// on exactly one spurious blank line in the middle of a hunk. A strict
// applier throws the whole patch away for that; a tolerant applier
// saves it.
//
// Rules:
//   - Matching is normalized: blank lines are ignored on both sides
//     and lines are compared trimmed. Only the CHANGE lines (+/-)
//     come from the model; context lines locate the hunk but the
//     FILE's own lines are kept.
//   - All-or-nothing: every hunk of every file must match, or no
//     file is written at all. A partially applied patch never lands.
//   - The build/test gate still decides whether the patch ships —
//     fuzzy application only gets a near-miss patch to the gate.
//     The step record notes `appliedWith: "fuzzy"` when it is used.
//   - New files (--- /dev/null) are created; deletions
//     (+++ /dev/null) remove the file. Hunk counts are ignored
//     entirely (the header's start line is only a tie-breaker).

import * as fs from "fs";
import * as path from "path";

export interface Hunk {
    oldStart: number;
    body: { kind: "context" | "add" | "remove"; text: string }[];
}

export interface ParsedFile {
    /** Repo-relative path (b-side), e.g. contrib/ai-lang/src/x.ts */
    file: string;
    isNew: boolean;
    isDelete: boolean;
    hunks: Hunk[];
}

export interface FuzzyResult {
    ok: boolean;
    error?: string;
    filesChanged: string[];
}

const HUNK_HEADER = /^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@/;

export function parseDiff(diff: string): ParsedFile[] {
    const files: ParsedFile[] = [];
    let current: ParsedFile | null = null;
    let currentHunk: Hunk | null = null;
    const finishHunk = () => {
        if (current && currentHunk) current.hunks.push(currentHunk);
        currentHunk = null;
    };
    const finishFile = () => {
        finishHunk();
        if (current) files.push(current);
        current = null;
    };
    for (const rawLine of diff.split("\n")) {
        const line = rawLine.replace(/\r$/, "");
        const gitMatch = /^diff --git a\/(\S+) b\/(\S+)$/.exec(line);
        if (gitMatch) {
            finishFile();
            current = { file: gitMatch[2], isNew: false, isDelete: false, hunks: [] };
            continue;
        }
        if (line.startsWith("--- ")) {
            if (line === "--- /dev/null") {
                if (!current) current = { file: "", isNew: true, isDelete: false, hunks: [] };
                else current.isNew = true;
            } else if (!current) {
                const m = /^--- a\/(\S+)$/.exec(line);
                if (m) current = { file: m[1], isNew: false, isDelete: false, hunks: [] };
            }
            continue;
        }
        if (line.startsWith("+++ ")) {
            if (line === "+++ /dev/null" && current) current.isDelete = true;
            if (current && !current.file) {
                const m = /^\+\+\+ b\/(\S+)$/.exec(line);
                if (m) current.file = m[1];
            }
            continue;
        }
        const hunkMatch = HUNK_HEADER.exec(line);
        if (hunkMatch) {
            finishHunk();
            currentHunk = { oldStart: parseInt(hunkMatch[1], 10), body: [] };
            continue;
        }
        if (currentHunk) {
            if (line.startsWith("\\")) continue; // "\ No newline at end of file"
            if (line === "" && currentHunk.body.length > 0) {
                // A bare empty line in a hunk body is a blank context line
                // (models often omit the leading space).
                currentHunk.body.push({ kind: "context", text: "" });
                continue;
            }
            const kind = line[0] === "+" ? "add" : line[0] === "-" ? "remove" : "context";
            currentHunk.body.push({ kind, text: line.slice(1) });
        }
    }
    finishFile();
    return files.filter((f) => f.file);
}

interface Match {
    /** File line indices (0-based) matched by each old-line, in order. */
    indices: number[];
    /** For pure insertions (no old-lines): the 0-based insert position. */
    insertAt?: number;
}

/**
 * Find where a hunk's old-lines (context + removed, blanks dropped,
 * trimmed) occur in the file. Returns the match closest to the
 * hunk's stated start line, or null.
 */
function findHunkMatch(fileLines: string[], hunk: Hunk): Match | null {
    const oldLines = hunk.body
        .filter((l) => l.kind !== "add" && l.text.trim() !== "")
        .map((l) => l.text.trim());
    if (oldLines.length === 0) {
        // Pure insertion: anchor at the stated start line.
        const at = Math.max(0, Math.min(fileLines.length, hunk.oldStart - 1));
        return { indices: [], insertAt: at };
    }
    const trimmedFile = fileLines.map((l) => l.trim());
    let best: Match | null = null;
    let bestDist = Infinity;
    for (let start = 0; start < fileLines.length; start++) {
        if (trimmedFile[start] !== oldLines[0]) continue;
        const indices = [start];
        let ok = true;
        let fi = start + 1;
        for (let oi = 1; oi < oldLines.length; oi++) {
            // Skip blank file lines between matched lines.
            while (fi < fileLines.length && trimmedFile[fi] === "") fi++;
            if (fi >= fileLines.length || trimmedFile[fi] !== oldLines[oi]) {
                ok = false;
                break;
            }
            indices.push(fi);
            fi++;
        }
        if (!ok) continue;
        const dist = Math.abs(start - (hunk.oldStart - 1));
        if (dist < bestDist) {
            best = { indices };
            bestDist = dist;
        }
    }
    return best;
}

/**
 * Apply one hunk's +/- operations at a matched location. Context
 * lines keep the FILE's text; only added lines come from the model.
 * Returns the new file lines, or null if the hunk cannot be applied.
 */
function applyHunk(fileLines: string[], hunk: Hunk, match: Match & { insertAt?: number }): string[] | null {
    const oldLines = hunk.body.filter((l) => l.kind !== "add" && l.text.trim() !== "");
    if (oldLines.length === 0) {
        // Pure insertion.
        const added = hunk.body.filter((l) => l.kind === "add").map((l) => l.text);
        const at = match.insertAt ?? hunk.oldStart - 1;
        const clamped = Math.max(0, Math.min(fileLines.length, at));
        return [...fileLines.slice(0, clamped), ...added, ...fileLines.slice(clamped)];
    }
    if (match.indices.length !== oldLines.length) return null;
    // Map each old-line to its hunk operation.
    const ops = oldLines.map((l) => l.kind); // "context" | "remove"
    // Added lines grouped by how many old-lines precede them.
    const addsBefore: string[][] = Array.from({ length: oldLines.length + 1 }, () => []);
    let oldIdx = 0;
    for (const line of hunk.body) {
        if (line.kind === "add") {
            addsBefore[oldIdx].push(line.text);
        } else if (line.text.trim() !== "") {
            oldIdx++;
        }
        // Blank context/remove lines are ignored (the file's own
        // blanks are preserved by the span-keep rule below).
    }
    const first = match.indices[0];
    const last = match.indices[match.indices.length - 1];
    const matchedSet = new Map<number, number>();
    match.indices.forEach((fi, oi) => matchedSet.set(fi, oi));
    const out: string[] = [...fileLines.slice(0, first)];
    // Leading additions (before the first old-line).
    out.push(...addsBefore[0]);
    for (let fi = first; fi <= last; fi++) {
        const oi = matchedSet.get(fi);
        if (oi === undefined) {
            // Unmatched line inside the span: blank by construction —
            // keep the file's line.
            out.push(fileLines[fi]);
            continue;
        }
        if (ops[oi] === "context") out.push(fileLines[fi]);
        // "remove" drops the line.
        out.push(...addsBefore[oi + 1]);
    }
    out.push(...fileLines.slice(last + 1));
    return out;
}

export function fuzzyApply(diff: string, repoRoot: string): FuzzyResult {
    const files = parseDiff(diff);
    if (files.length === 0) return { ok: false, error: "no files in diff", filesChanged: [] };
    // Compute every file's new content in memory first; write nothing
    // until all files apply (all-or-nothing).
    const results = new Map<string, string[] | null>(); // null = delete
    for (const f of files) {
        const abs = path.join(repoRoot, f.file);
        if (f.isDelete) {
            if (!fs.existsSync(abs)) return { ok: false, error: `${f.file}: delete target does not exist`, filesChanged: [] };
            results.set(f.file, null);
            continue;
        }
        let lines: string[];
        if (f.isNew) {
            if (fs.existsSync(abs)) return { ok: false, error: `${f.file}: new file already exists`, filesChanged: [] };
            lines = [];
        } else {
            if (!fs.existsSync(abs)) return { ok: false, error: `${f.file}: file does not exist`, filesChanged: [] };
            lines = fs.readFileSync(abs, "utf-8").split("\n");
            // Drop the trailing empty element from a trailing newline;
            // it is restored on write.
            if (lines.length > 0 && lines[lines.length - 1] === "") lines.pop();
        }
        // Apply hunks top-to-bottom; each match is found in the
        // CURRENT (partially patched) content, so offsets stay valid.
        for (const hunk of f.hunks) {
            const match = findHunkMatch(lines, hunk);
            if (!match) {
                return {
                    ok: false,
                    error: `${f.file}: hunk at old line ${hunk.oldStart} does not match the file (fuzzy)`,
                    filesChanged: [],
                };
            }
            const next = applyHunk(lines, hunk, match);
            if (next === null) {
                return { ok: false, error: `${f.file}: hunk at old line ${hunk.oldStart} could not be applied (fuzzy)`, filesChanged: [] };
            }
            lines = next;
        }
        results.set(f.file, lines);
    }
    // All hunks matched: write.
    const changed: string[] = [];
    for (const [file, lines] of results) {
        const abs = path.join(repoRoot, file);
        if (lines === null) {
            fs.unlinkSync(abs);
        } else {
            fs.mkdirSync(path.dirname(abs), { recursive: true });
            fs.writeFileSync(abs, lines.join("\n") + "\n");
        }
        changed.push(file);
    }
    return { ok: true, filesChanged: changed };
}
