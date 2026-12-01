// Prompt-context builder (X1-AI): what the model sees.
//
// The first two live cycles proved the model cannot write a diff from
// file names alone: it replied with tool calls and `cat` commands,
// asking to read the code first. There is no agentic harness — the
// engine is a one-shot CLI call — so the loop must put the code IN the
// prompt.
//
// The hard constraint is cios-model's prompt cap: remote backends
// reject prompts over 60,000 characters (local: 16,384). This builder
// assembles a context section that fits a budget (default 46,000
// chars, leaving room for the task text and cios-model's own wrapper):
//   - always: ast.ts, errors.ts, schema.ts (small, central) + a test
//     excerpt (the check() pattern from smoke.test.ts).
//   - then: files whose keyword set matches the item text, full if
//     they fit, else abridged (header + matching top-level blocks),
//     else outline (header + declaration first-lines).
// Every included file is labeled with its repo path so the model can
// write correct diff headers.

import * as fs from "fs";
import * as path from "path";
import type { RoadmapItem } from "./roadmap";

export const CONTEXT_BUDGET_CHARS = 46000;

export interface ContextFile {
    file: string;
    mode: "full" | "abridged" | "outline" | "excerpt";
    chars: number;
}

export interface BuiltContext {
    text: string;
    files: ContextFile[];
    chars: number;
}

const ALWAYS_FULL = ["src/ast.ts", "src/errors.ts", "src/schema.ts"];

// File -> keyword stems. A file is a candidate when an item word
// contains one of its stems (or vice versa).
const FILE_KEYWORDS: Record<string, string[]> = {
    "src/transpiler.ts": ["infer", "runtime", "transpil", "codegen", "checker", "typecheck", "effect", "emit", "generat"],
    "src/parser.ts": ["pars", "syntax", "grammar", "ast"],
    "src/lexer.ts": ["lex", "token", "keyword"],
    "src/schema.ts": ["schema", "json", "infer"],
    "src/manifest.ts": ["manifest", "build", "hash"],
    "src/project.ts": ["project", "module", "import", "build"],
    "src/index.ts": ["cli", "aic", "command", "build"],
    "src/formatter.ts": ["format", "fmt"],
    "src/errors.ts": ["error", "diagnostic"],
    "src/ast.ts": ["ast", "node", "pars"],
    "grammar.ebnf": ["grammar", "syntax", "pars"],
    "linter.c": ["lint"],
};

const STOPWORDS = new Set([
    "the", "and", "for", "with", "that", "this", "from", "into", "over", "under", "when", "which", "such", "than",
    "then", "also", "must", "should", "could", "would", "been", "being", "have", "has", "will", "shall", "each",
    "other", "more", "most", "some", "any", "all", "per", "via", "its", "are",
]);

export function itemKeywords(item: RoadmapItem): string[] {
    const text = `${item.title} ${item.need} ${item.mapsTo} ${item.why}`.toLowerCase();
    const words = text.split(/[^a-z0-9+]+/).filter((w) => w.length >= 4 && !STOPWORDS.has(w));
    return [...new Set(words)];
}

function fileScore(file: string, keywords: string[]): number {
    const stems = FILE_KEYWORDS[file] || [];
    let score = 0;
    for (const stem of stems) {
        if (keywords.some((k) => k.includes(stem) || stem.includes(k))) score++;
    }
    return score;
}

const BLOCK_START = /^(export\s+)?(declare\s+)?(abstract\s+)?(class|function|interface|type|enum|const|let|var|async\s+function)\b/;

interface Block {
    startLine: number; // 1-based
    endLine: number; // 1-based, inclusive
    firstLine: string;
    text: string;
    classLine?: string; // enclosing class declaration, for methods
}

const CLASS_START = /^(export\s+)?(declare\s+)?(abstract\s+)?class\s+/;
// A method starts at exactly one indent level (4 spaces) inside a class:
// members live at 4 spaces, method bodies at 8+, so control-flow lines
// (if/for/while at 8 spaces) never match.
const METHOD_START = /^ {4}(public\s+|private\s+|protected\s+|static\s+|async\s+|get\s+|set\s+)*[A-Za-z_][A-Za-z0-9_]*\s*\(/;

/**
 * Split a TS file into a header (imports/comments) + blocks. A class is
 * split into its methods — otherwise a 1000-line class is a single
 * block and can never fit an abridged budget (the transpiler is
 * exactly that: one giant class).
 */
function splitBlocks(content: string): { header: string; blocks: Block[] } {
    const lines = content.split("\n");
    const starts: number[] = [];
    for (let i = 0; i < lines.length; i++) {
        if (BLOCK_START.test(lines[i])) starts.push(i);
    }
    const headerEnd = starts.length > 0 ? starts[0] : lines.length;
    const header = lines.slice(0, headerEnd).join("\n");
    const blocks: Block[] = [];
    for (let b = 0; b < starts.length; b++) {
        const start = starts[b];
        const end = b + 1 < starts.length ? starts[b + 1] - 1 : lines.length - 1;
        const firstLine = lines[start];
        if (CLASS_START.test(firstLine)) {
            const methodStarts: number[] = [];
            for (let i = start + 1; i <= end; i++) {
                if (METHOD_START.test(lines[i])) methodStarts.push(i);
            }
            if (methodStarts.length === 0) {
                blocks.push({ startLine: start + 1, endLine: end + 1, firstLine, text: lines.slice(start, end + 1).join("\n") });
                continue;
            }
            // Class header + fields before the first method.
            const firstMethod = methodStarts[0];
            if (firstMethod > start + 1) {
                blocks.push({
                    startLine: start + 1, endLine: firstMethod, firstLine,
                    text: lines.slice(start, firstMethod).join("\n"), classLine: firstLine,
                });
            }
            for (let m = 0; m < methodStarts.length; m++) {
                const ms = methodStarts[m];
                const me = m + 1 < methodStarts.length ? methodStarts[m + 1] - 1 : end;
                blocks.push({
                    startLine: ms + 1, endLine: me + 1, firstLine: lines[ms].trim(),
                    text: lines.slice(ms, me + 1).join("\n"), classLine: firstLine,
                });
            }
        } else {
            blocks.push({ startLine: start + 1, endLine: end + 1, firstLine, text: lines.slice(start, end + 1).join("\n") });
        }
    }
    return { header, blocks };
}

/**
 * Abridge a file to its most relevant top-level blocks, capped at
 * maxChars. Blocks are selected by keyword-hit count (most relevant
 * first) but displayed in file order. Returns null when not even the
 * header + one block fits.
 */
function abridge(content: string, file: string, keywords: string[], maxChars: number): string | null {
    const { header, blocks } = splitBlocks(content);
    const lowerKeywords = keywords.map((k) => k.toLowerCase());
    const scored = blocks
        .map((b) => {
            const lower = b.text.toLowerCase();
            return { block: b, hits: lowerKeywords.filter((k) => lower.includes(k)).length };
        })
        .filter((s) => s.hits > 0)
        .sort((a, b) => b.hits - a.hits || a.block.startLine - b.block.startLine);
    const ranked = scored.length > 0 ? scored.map((s) => s.block) : blocks.slice(0, 3);
    const chosen: Block[] = [];
    let size = header.length + 200; // header + banner + markers
    for (const b of ranked) {
        const blockText = `// --- lines ${b.startLine}-${b.endLine} of ${file} ---\n${b.text}`;
        if (size + blockText.length + 1 > maxChars) continue;
        chosen.push(b);
        size += blockText.length + 1;
    }
    if (chosen.length === 0) return null;
    chosen.sort((a, b) => a.startLine - b.startLine);
    const out: string[] = [
        `===== FILE: contrib/ai-lang/${file} (ABRIDGED — ${chosen.length} of ${blocks.length} blocks shown, most relevant first; ${blocks.length - chosen.length} omitted) =====`,
        header,
    ];
    const emittedClasses = new Set<string>();
    for (const b of chosen) {
        if (b.classLine && !emittedClasses.has(b.classLine)) {
            emittedClasses.add(b.classLine);
            out.push(`// ... inside ${b.classLine.trim()} (other members omitted)`);
        }
        out.push(`// --- lines ${b.startLine}-${b.endLine} of ${file} ---`);
        out.push(b.text);
    }
    return out.join("\n");
}

function outline(content: string, file: string): string {
    const { header, blocks } = splitBlocks(content);
    const out: string[] = [
        `===== FILE: contrib/ai-lang/${file} (OUTLINE ONLY — declarations, no bodies; the file did not fit the context budget) =====`,
        header,
    ];
    for (const b of blocks) {
        out.push(`// line ${b.startLine}: ${b.firstLine}`);
    }
    return out.join("\n");
}

export function buildContext(item: RoadmapItem, root: string, budget = CONTEXT_BUDGET_CHARS): BuiltContext {
    const keywords = itemKeywords(item);
    const files: ContextFile[] = [];
    const sections: string[] = [];
    let used = 0;

    const add = (file: string, section: string, mode: ContextFile["mode"]) => {
        sections.push(section);
        files.push({ file, mode, chars: section.length });
        used += section.length;
    };

    // Always-full small central files.
    for (const f of ALWAYS_FULL) {
        const p = path.join(root, f);
        if (!fs.existsSync(p)) continue;
        const content = fs.readFileSync(p, "utf-8");
        add(f, `===== FILE: contrib/ai-lang/${f} =====\n${content}`, "full");
    }

    // Test patterns excerpt (teaches the check() pattern).
    const smokePath = path.join(root, "tests", "smoke.test.ts");
    if (fs.existsSync(smokePath)) {
        const excerpt = fs.readFileSync(smokePath, "utf-8").split("\n").slice(0, 120).join("\n");
        add(
            "tests/smoke.test.ts",
            `===== FILE: contrib/ai-lang/tests/smoke.test.ts (first 120 lines: test patterns) =====\n${excerpt}`,
            "excerpt"
        );
    }

    // Candidate files, best-matching first, smaller first on ties.
    const candidates = Object.keys(FILE_KEYWORDS)
        .filter((f) => !ALWAYS_FULL.includes(f))
        .map((f) => ({ file: f, score: fileScore(f, keywords) }))
        .filter((c) => c.score > 0)
        .sort((a, b) => {
            if (b.score !== a.score) return b.score - a.score;
            const sa = fs.existsSync(path.join(root, a.file)) ? fs.statSync(path.join(root, a.file)).size : Infinity;
            const sb = fs.existsSync(path.join(root, b.file)) ? fs.statSync(path.join(root, b.file)).size : Infinity;
            return sa - sb;
        });

    for (const { file } of candidates) {
        const p = path.join(root, file);
        if (!fs.existsSync(p)) continue;
        const content = fs.readFileSync(p, "utf-8");
        const full = `===== FILE: contrib/ai-lang/${file} =====\n${content}`;
        if (used + full.length <= budget) {
            add(file, full, "full");
            continue;
        }
        // Cap one abridged file at 60% of the remaining budget so a
        // single big file (the transpiler) cannot starve the later
        // candidates — N1 also needs manifest.ts, and the greedy
        // packer takes the most relevant blocks first anyway.
        const remaining = budget - used;
        const abridged = abridge(content, file, keywords, Math.floor(remaining * 0.6));
        if (abridged !== null && abridged.length <= remaining) {
            add(file, abridged, "abridged");
            continue;
        }
        const outlined = outline(content, file);
        if (used + outlined.length <= budget) {
            add(file, outlined, "outline");
            continue;
        }
        // Does not fit even as an outline: note the omission so the
        // model knows the file exists but is unseen.
        const note = `===== FILE: contrib/ai-lang/${file} (NOT INCLUDED — did not fit the context budget; do not modify it in this patch) =====`;
        if (used + note.length <= budget) add(file, note, "outline");
    }

    return { text: sections.join("\n\n"), files, chars: used };
}
