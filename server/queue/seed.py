#!/usr/bin/env python3
"""Seed the CIOS dev queue from roadmap.py and write ~/cios/out/cios_os_roadmap.md.
Then run the Skynet driver's plan phase once so every M/L/XL job is split
into S jobs right away. Safe to re-run: refuses if the queue is not empty."""
import json, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cq, roadmap

HOME = Path.home()


def main():
    c = cq.db()
    if c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] and "--force" not in sys.argv:
        sys.exit("queue already seeded")
    core = {}; allj = {}
    with c:
        for mo, m in enumerate(roadmap.MILESTONES):
            deps = [j for k in m.get("deps", []) for j in core.get(k, [])]
            core[m["key"]] = []
            for j in m["jobs"]:
                size = j["size"]
                spec = dict(j.get("spec", {}))
                if size != "S":
                    spec["units"] = j["units"]
                    mm = "large" if any(u.get("hard") for u in j["units"]) else "mid"
                    if all(u["type"] == "doc" for u in j["units"]): mm = "tiny"
                    kind = "parent"
                else:
                    mm, kind = j["min"], j["kind"]
                jid = cq.add_job(c, j["title"], size, mm, kind, m["key"], mo, None, 0, deps if kind != "doc" else [], spec)
                if size in ("S", "M"):
                    core[m["key"]].append(jid)
                allj.setdefault(m["key"], []).append(jid)
            if not core[m["key"]]:  # milestone made only of L/XL jobs: depend on all of them
                core[m["key"]] = allj[m["key"]]
    # Skynet decomposition pass (plan phase stops after decomposing).
    sys.argv = [sys.argv[0]]
    import worker
    worker.RUN.mkdir(parents=True, exist_ok=True)
    worker.TIER = subprocess.run([str(worker.MODEL), "--tier"], text=True, capture_output=True, timeout=120).stdout.strip() or "tiny"
    cq.export_units(c, worker.RUN / "units.tsv")
    cq.export_snapshot(c, worker.RUN / "snapshot.tsv", worker.TIER)
    pp = worker.RUN / "seed-plan.tsv"
    worker.write_meta({"phase": "plan", "tier": worker.TIER, "snapshot": worker.RUN / "snapshot.tsv",
                       "units": worker.RUN / "units.tsv", "plan_path": pp})
    worker.skynet(timeout=900)
    with c:
        made = cq.apply_children(c, pp)
    print(f"Skynet split parents into {made} S jobs")
    write_md(c)


def write_md(c):
    out = ["# CIOS full-OS roadmap (dev queue)", "",
           f"Generated {time.strftime('%Y-%m-%d %H:%M %Z')} on the EC2 server from the repo at "
           + subprocess.run(["git", "-C", str(cq.QROOT / 'work/CIOS'), "rev-parse", "--short", "HEAD"], text=True, capture_output=True, timeout=30).stdout.strip()
           + " (CIOS 0.99.0). Milestones are in dependency order. Every M/L/XL job is split by Skynet into an ordered chain of S jobs "
             "(one doc section, header, function, test or wiring step each). A parent is done only when all of its children are merged.",
           "", "Model tiers: **tiny** = Qwen2.5-Coder-3B on this Ubuntu worker (docs drafts and verified test vectors only), **mid** = 7B-14B coder on a GPU server, "
           "**large** = Grok API or 32B+. S pieces that need a tier above the active one wait as blocked-needs-bigger-model.", "",
           "Live view: `cq list --top`, `cq counts`.", ""]
    for m in roadmap.MILESTONES:
        out += [f"## {m['key']}. {m['name']}", "", f"- **Depends on:** {', '.join(m.get('deps', [])) or 'nothing'}",
                f"- **In the repo today:** {m['have']}", f"- **Done when:** {m['exit']}", "", "| Job | Size | Min model | S pieces |", "|---|---|---|---|"]
        for r in c.execute("SELECT * FROM jobs WHERE milestone=? AND parent_id IS NULL ORDER BY id", (m["key"],)):
            n = c.execute("SELECT COUNT(*) FROM jobs WHERE parent_id=?", (r["id"],)).fetchone()[0]
            out.append(f"| #{r['id']} {r['title']} | {r['size']} | {r['min_model']} | {n or '-'} |")
        out.append("")
    out += ["## Honest limits", "",
            "- The local Qwen2.5-Coder-3B model drafts docs and test vectors; it cannot reliably write kernel code diffs, so code jobs still need the mid/large tier (GPU/Colab) or the 7B coder.",
            "- Real progress on M1 onward needs the mid tier (GPU server running llama-server) or the large tier (xAI key at ~/.config/cios/xai_key).",
            "- M12 (a browser that runs grok.com) means porting an existing engine plus a C++ runtime, TLS and a JavaScript engine. That is years of work for a human team; the queue tracks it so it is never lost.",
            "- Nothing here boots the OS image. Host compile and host tests only; QEMU checks run in GitHub CI.", ""]
    p = HOME / "cios/out/cios_os_roadmap.md"; p.write_text("\n".join(out)); print("wrote", p)


if __name__ == "__main__":
    main()
