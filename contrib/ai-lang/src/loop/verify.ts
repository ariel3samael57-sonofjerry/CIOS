/**
 * Source verification (X1-AI): before implementing a roadmap item, the
 * loop re-verifies the item's cited sources instead of trusting the
 * brief's summaries.
 *
 * How each citation is checked:
 *   - arXiv IDs (arXiv:NNNN.NNNNN) — fetch https://arxiv.org/abs/<id>,
 *     require HTTP 200. This is a hard gate: a fetchable source that
 *     fails to fetch fails the item.
 *   - URLs — fetch, require HTTP 200. Also a hard gate.
 *   - Named works (books, older papers, tools with no identifier) —
 *     checked against the Crossref API (free, no key) and, failing
 *     that, the Open Library search API (free, no key). A match
 *     verifies the work exists; no match records it as unverifiable.
 *
 * Verdict rule (documented, deliberate): an item proceeds when every
 * fetchable source verifies AND at least one source verifies overall.
 * A named work that cannot be machine-verified is recorded with its
 * reason but does not block the item on its own — the brief cites many
 * tools and books that have no fetchable identifier, and a strict
 * "every citation must fetch" rule would block nearly every item.
 * If NO source verifies at all, the item is skipped.
 */

export interface SourceCheck {
    citation: string;
    kind: "arxiv" | "url" | "named";
    verified: boolean;
    detail: string;
}

export interface VerificationResult {
    checks: SourceCheck[];
    passed: boolean;
    reason: string;
}

const FETCH_TIMEOUT_MS = 20000;

async function fetchText(url: string, timeoutMs = FETCH_TIMEOUT_MS): Promise<{ status: number; text: string }> {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), timeoutMs);
    try {
        const res = await fetch(url, {
            signal: ctrl.signal,
            headers: { "User-Agent": "CIOS ai-lang evolution loop (source verification)" },
        });
        const text = await res.text();
        return { status: res.status, text };
    } finally {
        clearTimeout(timer);
    }
}

/** Split a "Research/source:" line into individual citations. */
export function splitCitations(research: string): string[] {
    return research
        .split(/;\s*/)
        .map((s) => s.trim())
        .filter((s) => s.length > 0);
}

function arxivIdOf(citation: string): string | null {
    const m = /arXiv:(\d{4}\.\d{4,5})/i.exec(citation);
    return m ? m[1] : null;
}

function urlOf(citation: string): string | null {
    const m = /(https?:\/\/[^\s),;]+)/.exec(citation);
    return m ? m[1].replace(/[).]+$/, "") : null;
}

async function checkArxiv(id: string): Promise<SourceCheck> {
    const citation = `arXiv:${id}`;
    try {
        const { status, text } = await fetchText(`https://arxiv.org/abs/${id}`);
        if (status !== 200) {
            return { citation, kind: "arxiv", verified: false, detail: `arxiv.org/abs/${id} returned HTTP ${status}` };
        }
        const title = /<title>([^<]*)<\/title>/i.exec(text)?.[1]?.replace(/\s+/g, " ").trim() || "(title not parsed)";
        return { citation, kind: "arxiv", verified: true, detail: `HTTP 200; ${title}` };
    } catch (e) {
        return { citation, kind: "arxiv", verified: false, detail: `fetch failed: ${String(e)}` };
    }
}

async function checkUrl(url: string): Promise<SourceCheck> {
    try {
        const { status } = await fetchText(url);
        if (status !== 200) {
            return { citation: url, kind: "url", verified: false, detail: `returned HTTP ${status}` };
        }
        return { citation: url, kind: "url", verified: true, detail: "HTTP 200" };
    } catch (e) {
        return { citation: url, kind: "url", verified: false, detail: `fetch failed: ${String(e)}` };
    }
}

async function checkNamed(citation: string): Promise<SourceCheck> {
    // Crossref bibliographic search (free, no key).
    try {
        const q = encodeURIComponent(citation.slice(0, 200));
        const { status, text } = await fetchText(
            `https://api.crossref.org/works?query.bibliographic=${q}&rows=1&select=DOI,title,score`
        );
        if (status === 200) {
            const data = JSON.parse(text) as {
                message?: { items?: { DOI?: string; title?: string[]; score?: number }[] };
            };
            const item = data.message?.items?.[0];
            if (item && (item.score || 0) > 20) {
                return {
                    citation,
                    kind: "named",
                    verified: true,
                    detail: `Crossref match: ${(item.title || ["(untitled)"])[0]} (${item.DOI || "no DOI"}, score ${item.score})`,
                };
            }
        }
    } catch {
        // fall through to Open Library
    }
    // Open Library title search (free, no key) — mainly for books.
    try {
        const q = encodeURIComponent(citation.slice(0, 120));
        const { status, text } = await fetchText(`https://openlibrary.org/search.json?title=${q}&limit=1`);
        if (status === 200) {
            const data = JSON.parse(text) as { numFound?: number; docs?: { title?: string }[] };
            if ((data.numFound || 0) > 0) {
                return {
                    citation,
                    kind: "named",
                    verified: true,
                    detail: `Open Library match: ${data.docs?.[0]?.title || "(untitled)"} (${data.numFound} result(s))`,
                };
            }
        }
    } catch {
        // fall through to unverified
    }
    return {
        citation,
        kind: "named",
        verified: false,
        detail: "no machine-checkable identifier and no Crossref/Open Library match — recorded as unverifiable (named work or tool)",
    };
}

export async function verifySources(research: string): Promise<VerificationResult> {
    const citations = splitCitations(research);
    if (citations.length === 0) {
        return { checks: [], passed: false, reason: "item cites no sources" };
    }
    const checks: SourceCheck[] = [];
    for (const c of citations) {
        const arxiv = arxivIdOf(c);
        if (arxiv) {
            checks.push(await checkArxiv(arxiv));
            continue;
        }
        const url = urlOf(c);
        if (url) {
            checks.push(await checkUrl(url));
            continue;
        }
        checks.push(await checkNamed(c));
    }
    const fetchableFailed = checks.filter((c) => c.kind !== "named" && !c.verified);
    const anyVerified = checks.some((c) => c.verified);
    if (fetchableFailed.length > 0) {
        return {
            checks,
            passed: false,
            reason: `fetchable source(s) failed verification: ${fetchableFailed.map((c) => c.citation).join(", ")}`,
        };
    }
    if (!anyVerified) {
        return { checks, passed: false, reason: "no cited source could be verified" };
    }
    const unverifiedNamed = checks.filter((c) => c.kind === "named" && !c.verified);
    return {
        checks,
        passed: true,
        reason:
            unverifiedNamed.length > 0
                ? `verified ${checks.filter((c) => c.verified).length}/${checks.length} sources; ${unverifiedNamed.length} named work(s) unverifiable by fetch (recorded, not blocking)`
                : `verified all ${checks.length} cited source(s)`,
    };
}
