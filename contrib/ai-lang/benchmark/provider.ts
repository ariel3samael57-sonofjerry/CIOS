export interface CompleteRequest {
    system: string;
    user: string;
    /** Benchmark bookkeeping — ignored by live providers. */
    taskId: string;
    lang: "ai" | "ts";
    attempt: number;
}

export interface CompleteResponse {
    content: string;
    totalTokens?: number;
}

export interface LLMProvider {
    readonly name: string;
    complete(req: CompleteRequest): Promise<CompleteResponse>;
}

/**
 * OpenAI-compatible chat provider. Configure with env vars:
 *   BENCH_API_KEY  (required)
 *   BENCH_URL      (default: https://api.openai.com/v1/chat/completions)
 *   BENCH_MODEL    (default: gpt-4o-mini)
 * Any OpenAI-compatible endpoint works (OpenAI, Together, Groq, OpenRouter,
 * a local llama.cpp server, etc.).
 */
export function openAIProvider(): LLMProvider {
    const key = process.env.BENCH_API_KEY;
    const url = process.env.BENCH_URL || "https://api.openai.com/v1/chat/completions";
    const model = process.env.BENCH_MODEL || "gpt-4o-mini";
    if (!key) {
        throw new Error("BENCH_API_KEY is not set. Export it (plus optional BENCH_URL, BENCH_MODEL) to run a live benchmark.");
    }
    return {
        name: `openai-compatible:${model}`,
        async complete(req) {
            const controller = new AbortController();
            const timer = setTimeout(() => controller.abort(), 120_000);
            try {
                const resp = await fetch(url, {
                    method: "POST",
                    signal: controller.signal,
                    headers: {
                        "Content-Type": "application/json",
                        Authorization: `Bearer ${key}`,
                    },
                    body: JSON.stringify({
                        model,
                        temperature: 0,
                        max_tokens: 2048,
                        messages: [
                            { role: "system", content: req.system },
                            { role: "user", content: req.user },
                        ],
                    }),
                });
                if (!resp.ok) {
                    throw new Error(`provider HTTP ${resp.status}: ${await resp.text()}`);
                }
                const data: any = await resp.json();
                return {
                    content: data.choices?.[0]?.message?.content ?? "",
                    totalTokens: data.usage?.total_tokens,
                };
            } finally {
                clearTimeout(timer);
            }
        },
    };
}

/**
 * Deterministic canned provider for harness self-tests: responses are
 * keyed "{taskId}:{lang}" and served in order, one per attempt. A missing
 * entry ends the sequence with an empty response (recorded as a failure).
 */
export function cannedProvider(
    responses: Record<string, string[]>
): LLMProvider {
    return {
        name: "canned",
        async complete(req) {
            const seq = responses[`${req.taskId}:${req.lang}`] ?? [];
            const content = seq[req.attempt - 1] ?? "";
            return { content, totalTokens: 0 };
        },
    };
}
