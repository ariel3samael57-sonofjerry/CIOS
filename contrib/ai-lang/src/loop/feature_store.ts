// Feature store with experience-log ranking (merged from Drive 1.1.0).
//
// The loop's secondary research input: feature candidates proposed by
// the observer (or seeded from the brief's Part F research threads).
// The roadmap (EVOLUTION-ROADMAP.md) is the primary work list; the
// feature store is the backlog the loop draws from when the roadmap
// has no pending items, and the place observer proposals land.
// Store path is evolution/features.jsonl in the package tree.

import * as fs from "fs";
import * as path from "path";
import { readExperienceLog } from "./selfdebug";

export interface FeatureCandidate {
    id: string;
    source_language: string;
    feature_name: string;
    description: string;
    relevance_score: number;
    proposed_syntax?: string;
    risks: string[];
    status: "proposed" | "testing" | "accepted" | "rejected";
    created: string;
    related_errors?: string[];
}

export function defaultStorePath(): string {
    return path.join(__dirname, "..", "..", "..", "evolution", "features.jsonl");
}

export function saveCandidate(c: FeatureCandidate, storePath = defaultStorePath()) {
    fs.mkdirSync(path.dirname(storePath), { recursive: true });
    fs.appendFileSync(storePath, JSON.stringify(c) + "\n");
}

export function loadCandidates(storePath = defaultStorePath()): FeatureCandidate[] {
    if (!fs.existsSync(storePath)) return [];
    return fs
        .readFileSync(storePath, "utf8")
        .trim()
        .split("\n")
        .filter(Boolean)
        .map((l) => JSON.parse(l));
}

export function rankCandidates(candidates: FeatureCandidate[]): FeatureCandidate[] {
    const log = readExperienceLog();
    const errorFreq: Record<string, number> = {};
    for (const e of log) {
        const code = e.errorCode as string | undefined;
        if (code) errorFreq[code] = (errorFreq[code] || 0) + 1;
    }

    return [...candidates]
        .map((c) => {
            let boost = 0;
            if (c.related_errors) {
                for (const code of c.related_errors) {
                    boost += (errorFreq[code] || 0) * 0.1;
                }
            }
            return { ...c, relevance_score: c.relevance_score + boost };
        })
        .sort((a, b) => b.relevance_score - a.relevance_score);
}

export function generateProposal(c: FeatureCandidate): string {
    return `# Feature Proposal: ${c.feature_name}

**Source language:** ${c.source_language}  
**Relevance score:** ${c.relevance_score.toFixed(2)}  
**Status:** ${c.status}  
**Created:** ${c.created}

## Description
${c.description}

## Proposed syntax / API
\`\`\`
${c.proposed_syntax || "(none)"}
\`\`\`

## Risks
${c.risks.map((r) => "- " + r).join("\n") || "- none listed"}

## Related error codes
${(c.related_errors || []).join(", ") || "none"}
`;
}

export function exampleCandidates(): FeatureCandidate[] {
    return [
        {
            id: "rust-async-001",
            source_language: "Rust",
            feature_name: "async/await sugar",
            description: "Lightweight async syntax similar to Rust's async blocks for effect(io) functions.",
            relevance_score: 0.85,
            proposed_syntax: "async fn fetch() -> Result<String, Error> effect(io) { ... }",
            risks: ["runtime complexity", "effect checker updates"],
            status: "proposed",
            created: new Date().toISOString(),
            related_errors: ["AI0102"],
        },
        {
            id: "zig-comptime-002",
            source_language: "Zig",
            feature_name: "comptime evaluation",
            description: "Limited compile-time execution for constants and generics.",
            relevance_score: 0.72,
            proposed_syntax: "comptime let SIZE: Int = 1024;",
            risks: ["compile time cost", "type system extension"],
            status: "proposed",
            created: new Date().toISOString(),
            related_errors: [],
        },
    ];
}
