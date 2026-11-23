// Deep OS upgrade (merged from Drive 1.1.0, PRESERVED BUT DORMANT).
//
// NOT run by the evolution cycle. The Drive 1.1.0 loop ran this
// unconditionally every cycle, but its outputs are stubbed simulations:
// probeHardware() returns hardcoded fake data (16 GB RAM, nvme0n1,
// eth0, gpu0 — not the real box), the "kernel patch" is a sketch, and
// the A/B upgrade only writes files under slots/ and os-upgrades-deep/.
// It touches nothing real — but it also produces nothing real, and the
// evolution loop's mission is developing the AI language, not the OS.
//
// Kept in the tree so the 1.1.0 merge is complete and the machinery is
// available if Adam ever wants a real OS-upgrade cycle. Enable it
// deliberately (call runDeepOsUpgrade from a driver) — never by
// accident. If it is ever enabled, probeHardware() must be replaced
// with real probing first.

import * as fs from "fs";
import * as path from "path";
import { runScheduledRelease, defaultPolicy } from "./release_runner";

export interface HardwareProfile {
    arch: string;
    cpu_features: string[];
    memory_bytes: number;
    devices: { name: string; kind: string; driver?: string }[];
    cios_version?: string;
}

export function probeHardware(): HardwareProfile {
    // Deeper stub: would parse /proc/cpuinfo, lspci, or CIOS sysfs
    return {
        arch: process.arch === "x64" ? "x86_64" : process.arch,
        cpu_features: ["avx2", "sse4.2", "aes"],
        memory_bytes: 16 * 1024 ** 3,
        devices: [
            { name: "nvme0n1", kind: "disk", driver: "nvme" },
            { name: "eth0", kind: "net", driver: "e1000" },
            { name: "gpu0", kind: "display", driver: "vesa" },
        ],
        cios_version: "0.73.0",
    };
}

export function generateKernelPatch(profile: HardwareProfile): string {
    const feats = profile.cpu_features.join(", ");
    return `// CIOS kernel adaptation patch (generated)
// Target: ${profile.arch} | features: ${feats} | CIOS ${profile.cios_version || "unknown"}

mod kernel_adapt;

pub fn early_init() effect(io) {
  ${profile.cpu_features.includes("avx2") ? "enable_avx_memcpy();" : "// no avx2"}
  ${profile.devices.some((d) => d.kind === "disk") ? "init_nvme();" : ""}
  log("hardware adapt applied");
}

pub fn health_check() -> Bool {
  return true; // real: probe devices, run memtest snippet
}
`;
}

export interface AbSlot {
    slot: "A" | "B";
    version: string;
    healthy: boolean;
    path: string;
}

export function simulateAbUpgrade(
    current: AbSlot,
    candidatePatch: string,
    newVersion: string
): { newSlot: AbSlot; switched: boolean; rolledBack: boolean } {
    const newSlot: AbSlot = {
        slot: current.slot === "A" ? "B" : "A",
        version: newVersion,
        healthy: true, // stub: would boot-test in VM
        path: `slots/${current.slot === "A" ? "B" : "A"}`,
    };
    fs.mkdirSync(newSlot.path, { recursive: true });
    fs.writeFileSync(path.join(newSlot.path, "kernel-patch.ai"), candidatePatch);
    fs.writeFileSync(path.join(newSlot.path, "version.txt"), newVersion);

    // Simulate health failure sometimes for demo
    const switched = newSlot.healthy;
    return {
        newSlot,
        switched,
        rolledBack: !switched,
    };
}

export async function runDeepOsUpgrade(ciosRef?: string) {
    const hw = probeHardware();
    const patch = generateKernelPatch(hw);

    const currentSlot: AbSlot = {
        slot: "A",
        version: "0.8.0",
        healthy: true,
        path: "slots/A",
    };

    const release = await runScheduledRelease({
        policy: { ...defaultPolicy, cadence: "monthly", human_gate: true, require_signature: true },
        currentVersion: currentSlot.version,
        stepId: "os-upgrade",
        stepTitle: "Deep OS upgrade (simulated)",
        summary: "Simulated A/B OS upgrade; no real system was modified.",
    });

    const ab = simulateAbUpgrade(currentSlot, patch, release.version);

    const out = "os-upgrades-deep";
    fs.mkdirSync(out, { recursive: true });
    fs.writeFileSync(path.join(out, "hardware.json"), JSON.stringify(hw, null, 2));
    fs.writeFileSync(path.join(out, "kernel-patch.ai"), patch);
    fs.writeFileSync(path.join(out, "ab-result.json"), JSON.stringify(ab, null, 2));
    fs.writeFileSync(path.join(out, "release.json"), JSON.stringify(release, null, 2));
    if (ciosRef) {
        fs.writeFileSync(path.join(out, "cios-ref.txt"), ciosRef);
    }

    return { hardware: hw, patch, release, ab };
}

if (require.main === module) {
    runDeepOsUpgrade("CIOS-kernel-0.73.0.zip").then((r) => {
        console.log("Deep OS upgrade cycle finished");
        console.log("Switched:", r.ab.switched, "Rolled back:", r.ab.rolledBack);
    });
}
