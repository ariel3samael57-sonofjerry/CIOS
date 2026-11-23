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
 *     that, the Open Library search API (free, no key). A match only
 *     counts when the returned work's title actually names the cited
 *     work (see titleMatchesName) — a bare relevance score is not
 *     enough, because a bibliographic query over the whole citation
 *     text matches on incidental words (the first dry-run "verified"
 *     Microsoft Guidance against a 1983 paper about jet selects).
 *     No match records the work as unverifiable.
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

/** Split a "Research/source:" line into individual citations.
 *  Semicolons inside parentheses do not split — the brief nests
 *  several works inside one parenthetical (e.g. "structured
 *  concurrency (Sústrik, 2016; Smith, ...; Trio nurseries)"). */
export function splitCitations(research: string): string[] {
    const parts: string[] = [];
    let depth = 0;
    let current = "";
    for (const ch of research) {
        if (ch === "(") depth++;
        if (ch === ")") depth = Math.max(0, depth - 1);
        if (ch === ";" && depth === 0) {
            if (current.trim().length > 0) parts.push(current.trim());
            current = "";
        } else {
            current += ch;
        }
    }
    if (current.trim().length > 0) parts.push(current.trim());
    return parts;
}

/**
 * The work's name: the citation's leading segment before any
 * parenthetical, dash, or comma — e.g. "Guidance" from
 * "Guidance (Microsoft) — token-level control ...", or
 * "Communicating Sequential Processes" from "Communicating Sequential
 * Processes (Hoare, 1978, CACM)".
 */
export function workNameOf(citation: string): string {
    return citation
        .split(/[(—–,]/)[0]
        .replace(/["“”]/g, "")
        .trim();
}

const STOPWORDS = new Set(["the", "a", "an", "of", "and", "for", "to", "in", "on", "with", "by", "its", "as", "or", "is"]);

/**
 * Relevance check for a named-work match. Multi-word names match when
 * the title contains the full name or any distinctive word from it.
 * Single-word names must EQUAL the title or START it (possibly with
 * a subtitle separator): a bare substring match is too weak for a
 * generic word — "Guidance" matched both a 1983 jet-select paper
 * (Crossref) and a counseling textbook ("Introduction to counseling
 * and guidance", Open Library). A tool with a generic one-word name
 * that no database titles a work after is recorded as unverifiable,
 * which is the honest outcome — and non-blocking by the verdict rule.
 */
export function titleMatchesName(title: string, name: string): boolean {
    const lowerTitle = title.toLowerCase().trim();
    const lowerName = name.toLowerCase().trim();
    if (!lowerName) return false;
    if (lowerTitle === lowerName) return true;
    const tokens = lowerName.split(/[^a-z0-9+]+/).filter((t) => t.length >= 3 && !STOPWORDS.has(t));
    if (tokens.length <= 1) {
        const token = tokens[0] || lowerName;
        return (
            lowerTitle.startsWith(token + ":") ||
            lowerTitle.startsWith(token + " -") ||
            lowerTitle.startsWith(token + " \u2014") ||
            lowerTitle.startsWith(token + " (")
        );
    }
    if (lowerTitle.includes(lowerName)) return true;
    const titleWords = new Set(lowerTitle.split(/[^a-z0-9+]+/).filter(Boolean));
    return tokens.some((t) => titleWords.has(t));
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
    const name = workNameOf(citation) || citation.slice(0, 80);
    // Crossref bibliographic search (free, no key), queried on the
    // work's name. The top hits are scanned for one whose title
    // actually names the work (relevance score alone is not enough).
    try {
        const q = encodeURIComponent(name);
        const { status, text } = await fetchText(
            `https://api.crossref.org/works?query.bibliographic=${q}&rows=3&select=DOI,title,score`
        );
        if (status === 200) {
            const data = JSON.parse(text) as {
                message?: { items?: { DOI?: string; title?: string[]; score?: number }[] };
            };
            for (const item of data.message?.items || []) {
                const title = (item.title || ["(untitled)"])[0];
                if ((item.score || 0) > 20 && titleMatchesName(title, name)) {
                    return {
                        citation,
                        kind: "named",
                        verified: true,
                        detail: `Crossref match: ${title} (${item.DOI || "no DOI"}, score ${item.score})`,
                    };
                }
            }
        }
    } catch {
        // fall through to Open Library
    }
    // Open Library title search (free, no key) — mainly for books.
    try {
        const q = encodeURIComponent(name);
        const { status, text } = await fetchText(`https://openlibrary.org/search.json?title=${q}&limit=3`);
        if (status === 200) {
            const data = JSON.parse(text) as { numFound?: number; docs?: { title?: string }[] };
            for (const doc of data.docs || []) {
                const title = doc.title || "(untitled)";
                if (titleMatchesName(title, name)) {
                    return {
                        citation,
                        kind: "named",
                        verified: true,
                        detail: `Open Library match: ${title} (${data.numFound} result(s))`,
                    };
                }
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
