// Observer automation (merged from Drive 1.1.0).
// Intended to be called by a scheduled automation or bot.
//
// Seeds the feature store with example candidates and writes the top
// proposal to evolution/proposals/. (Fixed vs Drive: the proposals
// directory is now created before writing — the original crashed when
// it did not exist.)

import * as fs from "fs";
import * as path from "path";
import { saveCandidate, exampleCandidates, rankCandidates, generateProposal } from "./feature_store";

export async function runObserverCycle(notes: string, sourceLang: string) {
    // In full system: call feature_observer.ai via the runtime
    // For now: seed with examples + accept external notes later
    const candidates = exampleCandidates();
    for (const c of candidates) {
        c.source_language = sourceLang;
        saveCandidate(c);
    }

    const ranked = rankCandidates(candidates);
    const top = ranked[0];
    if (top) {
        const proposal = generateProposal(top);
        const dir = path.join(__dirname, "..", "..", "..", "evolution", "proposals");
        fs.mkdirSync(dir, { recursive: true });
        fs.writeFileSync(path.join(dir, `${top.id}.md`), proposal);
        console.log("Top proposal written:", top.feature_name);
    }
    return ranked;
}

if (require.main === module) {
    runObserverCycle("Recent Rust async improvements...", "Rust");
}
