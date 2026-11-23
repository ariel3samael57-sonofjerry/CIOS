// Enriched build manifest generator (merged from Drive 1.1.0).
// Extends the build manifest with hardware profile, performance
// counters, and module lists. Fixed vs Drive: the version is now a
// parameter (the original hardcoded "0.8.0-phase0").

import * as crypto from "crypto";
import * as os from "os";
import * as fs from "fs";

export interface HardwareProfile {
    arch: string;
    platform: string;
    cpuFeatures: string[];
    totalMemory: number;
    freemem: number;
}

export interface PerformanceCounters {
    typecheckMs: number;
    effectcheckMs: number;
    transpileMs: number;
    totalMs: number;
}

export interface EnrichedManifest {
    ai_version: string;
    source: string;
    source_hash: string;
    ast_hash: string;
    hardware_profile: HardwareProfile;
    performance: PerformanceCounters;
    modules: string[];
    infer_calls: unknown[];
    effects: string[];
    test_results?: { passed: number; failed: number; skipped: number };
}

export function collectHardwareProfile(): HardwareProfile {
    return {
        arch: os.arch(),
        platform: os.platform(),
        cpuFeatures: process.arch === "x64" ? ["sse4.2", "avx"] : [],
        totalMemory: os.totalmem(),
        freemem: os.freemem(),
    };
}

export function generateEnrichedManifest(
    sourcePath: string,
    source: string,
    astHash: string,
    modules: string[],
    inferCalls: unknown[],
    effects: string[],
    timings: { typecheck: number; effect: number; transpile: number },
    aiVersion = "1.1.0"
): EnrichedManifest {
    return {
        ai_version: aiVersion,
        source: sourcePath,
        source_hash: "sha256:" + crypto.createHash("sha256").update(source).digest("hex"),
        ast_hash: astHash,
        hardware_profile: collectHardwareProfile(),
        performance: {
            typecheckMs: timings.typecheck,
            effectcheckMs: timings.effect,
            transpileMs: timings.transpile,
            totalMs: timings.typecheck + timings.effect + timings.transpile,
        },
        modules,
        infer_calls: inferCalls,
        effects,
    };
}

export function writeManifest(path: string, manifest: EnrichedManifest) {
    fs.writeFileSync(path, JSON.stringify(manifest, null, 2));
}
