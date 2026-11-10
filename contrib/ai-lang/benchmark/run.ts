import * as fs from "fs";
import * as path from "path";
import { TASKS } from "./tasks";
import { openAIProvider } from "./provider";
import { runBenchmark, formatMarkdown, Lang } from "./harness";

function parseArgs(argv: string[]): Record<string, string> {
    const args: Record<string, string> = {};
    for (let i = 0; i < argv.length; i++) {
        if (argv[i].startsWith("--")) {
            const key = argv[i].slice(2);
            // Collect values until the next flag, so "--tasks a b --out x"
            // and "--tasks a,b" both work.
            const values: string[] = [];
            while (i + 1 < argv.length && !argv[i + 1].startsWith("--")) {
                values.push(argv[++i]);
            }
            args[key] = values.length > 0 ? values.join(" ") : "true";
        }
    }
    return args;
}

async function main() {
    const args = parseArgs(process.argv.slice(2));
    const langs = (args.langs || "ai,ts").split(",") as Lang[];
    const taskIds = args.tasks ? args.tasks.split(/[\s,]+/).filter(Boolean) : null;
    const tasks = taskIds ? TASKS.filter((t) => taskIds.includes(t.id)) : TASKS;
    const maxAttempts = Number(args.attempts || 3);
    const out = args.out || "benchmark-results.json";

    if (tasks.length === 0) {
        console.error("No tasks selected. Available task ids: " + TASKS.map((t) => t.id).join(", "));
        process.exit(1);
    }

    const provider = openAIProvider();
    console.log(`Running benchmark: provider=${provider.name}, tasks=${tasks.map((t) => t.id).join(",")}, langs=${langs.join(",")}, maxAttempts=${maxAttempts}`);

    const report = await runBenchmark(provider, tasks, langs, maxAttempts);

    // Normalize to a stem so --out results.md and --out results.json both
    // produce distinct results.json and results.md files.
    const resolved = path.resolve(out);
    const stem = resolved.replace(/\.(json|md)$/, "");
    const jsonPath = stem + ".json";
    const mdPath = stem + ".md";
    fs.mkdirSync(path.dirname(stem), { recursive: true });
    fs.writeFileSync(jsonPath, JSON.stringify(report, null, 2));
    fs.writeFileSync(mdPath, formatMarkdown(report));
    console.log("\n" + formatMarkdown(report));
    console.log(`\nFull results: ${jsonPath} (JSON) and ${mdPath} (Markdown)`);
}

main().catch((e) => { console.error(e); process.exit(1); });
