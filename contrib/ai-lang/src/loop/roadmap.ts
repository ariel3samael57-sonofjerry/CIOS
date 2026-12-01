import * as fs from "fs";
import * as path from "path";

/**
 * The evolution roadmap (X1-AI): the research brief at
 * contrib/ai-lang/EVOLUTION-ROADMAP.md is the loop's work list.
 *
 * This module parses the brief into work items and orders them per the
 * brief's Part H phasing. The brief itself is never edited by the loop
 * (it is the source document); progress lives in evolution/state.json.
 *
 * Item IDs: N1–N15 (Part A, AI-native needs), L1–L7 (Part C, liaison),
 * I1–I6 (Part D, interop), M1–M6 (Part E, industry modules),
 * G1–G10 (Part F, general PL agenda). Part G is rejected ideas — the
 * loop must never implement those (they have no item headings, so the
 * parser never sees them as work).
 *
 * Phase order (from Part H). Phase 0 (A1–A5) is the foundation the
 * survey defined; it is marked done in the state file once the
 * corresponding work lands. M3's core-stdlib seeding is Phase 0 work
 * and ongoing; the M3 item itself is ordered in Phase 6 with the rest
 * of Part E. G-items in Phase 6 follow the brief's guidance: G1/G2
 * first (the Kraken port needs both), G4 early (small), G3 next
 * (feeds N11), then G5–G10 in numeric order.
 *
 * DECISION GATES: G8 (gradual typing) is flagged in the brief as
 * needing Adam's explicit decision before implementation. The loop
 * NEVER implements G8 unless evolution/G8-APPROVED.md exists (a human
 * creates it to record the decision). When the loop reaches G8 without
 * the marker, it records a decision-gated skip and moves on.
 */

export interface RoadmapItem {
    id: string;
    title: string;
    part: string; // "A" | "C" | "D" | "E" | "F"
    phase: number;
    size: string;
    need: string;
    research: string; // raw "Research/source:" line (citations)
    mapsTo: string;
    why: string;
}

export type ItemStatus = "pending" | "done" | "blocked";

export interface ItemState {
    status: ItemStatus;
    attempts: number;
    lastAttempt?: string;
    lastReason?: string;
    commit?: string;
    doneAt?: string;
}

export interface EvolutionState {
    version: number;
    items: Record<string, ItemState>;
    cycles: number;
    lastCycle?: string;
    lastItem?: string;
}

// Phase order from Part H of the brief. Each phase lists its item IDs
// in the order the loop attempts them. G8 IS in the table (its Part H
// position, after G7): pickNext enforces the decision gate, so without
// the approval marker G8 is skipped and recorded — but with the marker
// present the loop can actually attempt it. Leaving G8 out of the
// table would have made the approval marker dead code.
export const PHASE_ORDER: { phase: number; items: string[] }[] = [
    { phase: 0, items: ["A1", "A2", "A3", "A4", "A5"] },
    { phase: 1, items: ["N1", "N3", "N9"] },
    { phase: 2, items: ["N2", "N4", "N5", "N7", "N8"] },
    { phase: 3, items: ["L1", "L2", "L4", "L3", "L5"] },
    { phase: 4, items: ["I1", "I2", "I6", "I3", "I4", "I5"] },
    { phase: 5, items: ["N13", "N12", "N11", "N6", "N10", "N14", "N15", "L6", "L7"] },
    { phase: 6, items: ["M1", "M2", "M3", "M4", "M5", "M6", "G1", "G2", "G4", "G3", "G5", "G6", "G7", "G8", "G9", "G10"] },
];

// Items that need a human decision before the loop may implement them.
// The marker file (relative to the evolution dir) records the decision.
export const DECISION_GATED: Record<string, { marker: string; reason: string }> = {
    G8: {
        marker: "G8-APPROVED.md",
        reason: "gradual typing is flagged in the brief (Part F, G8) as needing Adam's explicit decision before implementation",
    },
};

export const MAX_ATTEMPTS = 3;

export function phaseOf(id: string): number {
    for (const p of PHASE_ORDER) {
        if (p.items.includes(id)) return p.phase;
    }
    return 99;
}

export function orderedIds(): string[] {
    return PHASE_ORDER.flatMap((p) => p.items);
}

/**
 * Parse the brief into work items. Item headings look like
 * `### N1. Constrained / structured generation — ...` and each item
 * carries `- **Research/source:** ...`, `- **Size:** ...`,
 * `- **Maps to:** ...`, `- **The need:** ...` / `- **The problem:** ...`
 * and `- **Why for THIS language:** ...` / `- **Why ...:** ...` lines.
 * Phase 0 items (A1–A5) have no such headings in the brief — they are
 * synthesized from the Part H Phase 0 list (the survey's A1–A5).
 */
export function parseRoadmap(briefPath: string): RoadmapItem[] {
    const text = fs.readFileSync(briefPath, "utf-8");
    const items: RoadmapItem[] = [];

    // Split on item headings: ### <ID>. <title>
    const headingRe = /^### ([NLIMFG]\d+)\. (.+)$/gm;
    const headings: { id: string; title: string; index: number }[] = [];
    let m: RegExpExecArray | null;
    while ((m = headingRe.exec(text)) !== null) {
        headings.push({ id: m[1], title: m[2].trim(), index: m.index });
    }

    const field = (body: string, label: string): string => {
        const re = new RegExp(`^- \\*\\*${label}:\\*\\* (.*)$`, "m");
        const hit = re.exec(body);
        return hit ? hit[1].trim() : "";
    };

    for (let i = 0; i < headings.length; i++) {
        const h = headings[i];
        const end = i + 1 < headings.length ? headings[i + 1].index : text.length;
        const body = text.slice(h.index, end);
        const part = h.id[0] === "N" ? "A" : h.id[0] === "L" ? "C" : h.id[0] === "I" ? "D" : h.id[0] === "M" ? "E" : "F";
        items.push({
            id: h.id,
            title: h.title,
            part,
            phase: phaseOf(h.id),
            size: field(body, "Size"),
            need: field(body, "The need") || field(body, "The problem") || field(body, "The role") || field(body, "The goal"),
            research: field(body, "Research/source"),
            mapsTo: field(body, "Maps to"),
            why: field(body, "Why for THIS language") || field(body, "Why for this language") || "",
        });
    }

    // Phase 0 (A1–A5) has no item headings; synthesize from the survey.
    const phase0: RoadmapItem[] = [
        { id: "A1", title: "Implement for/in loops", part: "0", phase: 0, size: "S", need: "for/in keywords are reserved but unimplemented.", research: "CIOS language survey 2026-11-23 (A1).", mapsTo: "Parser, type checker, transpiler, tests.", why: "Removes the largest spec-vs-implementation discrepancy." },
        { id: "A2", title: "Wire the formatter and linter into aic and npm test", part: "0", phase: 0, size: "S", need: "Both tools exist but are unreachable from aic and npm test.", research: "CIOS language survey 2026-11-23 (A2).", mapsTo: "aic fmt / aic lint; npm test runs tests/lint.", why: "Makes fmt/lint real developer tools." },
        { id: "A3", title: "Split Int/Float in the type checker", part: "0", phase: 0, size: "S/M", need: "Both map to TypeScript number, so integer-only arithmetic is not enforced.", research: "CIOS language survey 2026-11-23 (A3).", mapsTo: "Static checker enforcing the split; Int/Int is integer division.", why: "The type system's core promise." },
        { id: "A4", title: "Cross-module / project-wide builds", part: "0", phase: 0, size: "M", need: "aic checks each file standalone; import exists but nothing checks across files.", research: "CIOS language survey 2026-11-23 (A4).", mapsTo: "Module resolution + aic build.", why: "Multi-file programs; a real stdlib." },
        { id: "A5", title: "Fix or retire sol-emit's stub bodies", part: "0", phase: 0, size: "S", need: "sol-emit emits // TODO as every function body.", research: "CIOS language survey 2026-11-23 (A5).", mapsTo: "Retire sol-emit; sol-emit-aigen is the only emitter.", why: "Safe contract generation." },
    ];
    return [...phase0, ...items];
}

export function loadState(statePath: string): EvolutionState {
    if (!fs.existsSync(statePath)) {
        return { version: 1, items: {}, cycles: 0 };
    }
    return JSON.parse(fs.readFileSync(statePath, "utf-8")) as EvolutionState;
}

export function saveState(statePath: string, state: EvolutionState): void {
    fs.mkdirSync(path.dirname(statePath), { recursive: true });
    fs.writeFileSync(statePath, JSON.stringify(state, null, 2) + "\n");
}

export function itemState(state: EvolutionState, id: string): ItemState {
    return state.items[id] || { status: "pending", attempts: 0 };
}

export function isDecisionGated(id: string, evolutionDir: string): { gated: boolean; reason?: string } {
    const gate = DECISION_GATED[id];
    if (!gate) return { gated: false };
    if (fs.existsSync(path.join(evolutionDir, gate.marker))) return { gated: false };
    return { gated: true, reason: gate.reason };
}

/**
 * Pick the next item the loop should attempt: the highest-priority
 * (lowest phase, earliest in its phase) item that is pending, not
 * decision-gated, and under its attempt budget. Also returns the
 * decision-gated items encountered before it, so the cycle can record
 * their skips. When `item` is null there is nothing left to attempt —
 * the cycle then logs "no pending roadmap items" and exits cleanly.
 * A gated item is NEVER returned as the item to attempt.
 */
export function pickNext(
    items: RoadmapItem[],
    state: EvolutionState,
    evolutionDir: string
): { item: RoadmapItem | null; skippedGated: RoadmapItem[] } {
    const byId = new Map(items.map((i) => [i.id, i]));
    const skippedGated: RoadmapItem[] = [];
    for (const id of orderedIds()) {
        const item = byId.get(id);
        if (!item) continue;
        const st = itemState(state, id);
        if (st.status === "done" || st.status === "blocked") continue;
        if (st.attempts >= MAX_ATTEMPTS) continue;
        const gate = isDecisionGated(id, evolutionDir);
        if (gate.gated) {
            skippedGated.push(item);
            continue;
        }
        return { item, skippedGated };
    }
    return { item: null, skippedGated };
}
