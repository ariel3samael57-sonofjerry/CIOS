# AI Language Research Brief — Evolution Roadmap for the Closed Loop

**Date:** 2026-11-23
**Purpose:** This is the closed loop's work list. The AI lang 1.1.0 closed-loop automation is being merged and kickstarted; the loop will develop the AI language itself, based on research into what an AI-native language needs. This brief tells it what to build, in what order, grounded in real research and real systems. Every claim below cites a real paper, project, or document — no invented citations.

**The end state Adam wants:**
1. **Self-evolving AI lang** — the loop develops the language itself from this research.
2. **Liaison/hub role** — AI lang assists in developing the other CIOS languages (Skynet, Seal, Reptilian, etc.).
3. **Intercommunication** — all CIOS languages can call each other and exchange data.
4. **Industry modules** — the languages grow module libraries equivalent to what other ecosystems have, for industry verticals.
5. **General PL research agenda** — the languages research and develop solutions to programming problems generally.
6. **Downstream target** — eventually, the Kraken bot engine is ported to the compiled CIOS language system (future goal; the live paper bot keeps running untouched).

## Current state of AI lang (v0.1.1)

Statically typed, C-syntax, in `contrib/ai-lang/` of the CIOS repo. LLM inference is a checked primitive (`infer<T>`), effects are enforced, manifests are auditable, and it compiles to TypeScript via a strict type checker. It has a lexer, parser, transpiler, effect checker, formatter, linter, and Solidity emitters. It does **not** yet have: `for`/`in` loops, cross-module builds, an Int/Float distinction, or a real stdlib beyond `io::println`/`io::print`. Those foundation gaps are the loop's Phase 0 (see Part H) — the survey's A1–A5 items — and everything in this brief builds on top of them.

## How to use this brief

- **Sizes:** S = days of loop work, M = a week or two, L = several weeks / a research-grade effort.
- **Filter rule:** every proposal must fit AI lang's design — statically typed, C-syntax, `infer<T>` as a checked primitive, enforced effects, auditable manifests. Ideas that contradict the design are listed in Part G with reasons, not silently dropped.
- **Evidence rule:** when the loop implements an item, it should verify the cited source (paper, docs, or code) rather than trusting this brief's summary of it.
- **Numbering:** N = core AI-native needs, L = liaison capabilities, I = interop, M = industry modules, G = general PL agenda.

---

## Part A — What an AI-native language needs (prioritized)

### N1. Constrained / structured generation — `infer<T>` must guarantee typed output
- **The need:** An LLM call that returns "whatever text" cannot be a checked primitive. The type `T` in `infer<T>` must be enforced at generation time, not just validated after the fact — otherwise every inference site needs hand-written retry/parse logic, and the static type system lies.
- **Research/source:** LMQL (Beurer-Kellner et al., arXiv:2212.06094, PLDI '23) — a query language for LLMs with constrained decoding and follow maps that prune the token search space; Guidance (Microsoft) — token-level control with `select`/`gen` constraints and handlebars-style templates; Outlines (Willard & Louf, arXiv:2307.09702) — regex/CFG-constrained generation via finite-state index; SGLang (Zheng et al., arXiv:2312.07104, NeurIPS 2024) — compressed finite-state machines for structured output.
- **Maps to:** The compiler lowers `infer<T>` to a schema-constrained call: the type `T` generates a JSON schema / grammar, and the runtime either uses the provider's structured-output mode or runs constrained decoding (Outlines-style). Retries on validation failure are compiler-generated, counted, and recorded in the manifest.
- **Why for THIS language:** `infer<T>` is the language's signature primitive. If its output isn't guaranteed to be a `T`, the whole "checked primitive" claim collapses. This is the single highest-leverage feature in the brief.
- **Size:** M

### N2. First-class tool use / function calling
- **The need:** Agents do useful work by calling tools (APIs, code, search, databases). Tool calls must be typed, effect-checked, and auditable — not stringly-typed JSON blobs assembled by the model.
- **Research/source:** ReAct (Yao et al., arXiv:2210.03629, ICLR 2023) — interleaving reasoning and acting in LLMs; Toolformer (Schick et al., arXiv:2302.04761) — LLMs that teach themselves to use tools via API calls; the function-calling interfaces of modern LLM providers (typed tool schemas, structured arguments).
- **Maps to:** A `tool` declaration: a typed function with a name, description, typed parameters, and an effect set. The compiler generates the provider's tool schema from the declaration, type-checks the model's arguments against it, and routes calls through the effect system so a tool's side effects (network, filesystem, money) are visible in the function's effect signature.
- **Why for THIS language:** AI lang already enforces effects. Tool use is the natural extension: an LLM's tools are just effectful functions, and the effect checker is exactly the mechanism that makes them safe. No other AI language has a real effect system to build this on.
- **Size:** M

### N3. Cost, latency, and token budgets as first-class declarations
- **The need:** LLM calls cost money and time, and the cost is unbounded by default. Budgets must be declared, enforced, and auditable — a program that can spend $10,000 in a loop is a bug the type system should catch.
- **Research/source:** FrugalGPT (Chen, Zaharia & Zou, arXiv:2305.05176) — cascades and routing across models to cut cost up to 98% at equal quality; RouteLLM-style routing (learned model routing by query difficulty); LMQL's reported cost savings from constrained decoding (fewer wasted tokens).
- **Maps to:** Budget declarations on `infer` sites and on programs (`budget { tokens: 100_000; usd: 5.00; latency_ms: 30_000 }`), enforced at runtime with hard stops; a routing policy type (cascade: try cheap model, escalate on low confidence); spend recorded per call in the manifest. The compiler can statically estimate worst-case token cost for straight-line code.
- **Why for THIS language:** The auditable-manifest design already records what happened; budgets are the other half — declaring what is *allowed* to happen. This is also the feature that makes the self-evolving loop safe to run unattended.
- **Size:** S/M

### N4. Agent orchestration primitives
- **The need:** Multi-step agents (plan → act → observe → reflect → replan) are currently hand-rolled state machines in every framework. The language should make the loop a primitive, with checkpointing and resumability built in.
- **Research/source:** ReAct (Yao et al., arXiv:2210.03629); Generative Agents (Park et al., arXiv:2304.03442, UIST '23) — memory stream, reflection, planning in a persistent agent architecture; LangGraph (LangChain) — graph-based orchestration with explicit state, checkpoints, and human-in-the-loop interrupts; AutoGen (Microsoft; now in maintenance mode, succeeded by the Microsoft Agent Framework) — multi-agent conversation patterns.
- **Maps to:** An `agent` block: a declared loop with plan/act/observe/reflect steps, typed state, checkpointing to durable storage, and interrupt/resume. The compiler lowers it to the runtime's loop, and the effect system tracks what each step may do. Human-in-the-loop interrupts are a first-class step type (even though the closed loop itself runs without a human gate — other programs need one).
- **Why for THIS language:** AI lang's whole point is programs that *use* LLMs. If every agent is a hand-rolled loop, the language adds nothing over a library. Making the agent loop a primitive — with the effect system tracking what it can do — is the language's reason to exist.
- **Size:** M/L

### N5. Memory and context management
- **The need:** LLMs have finite context windows, but agents need long-lived memory. The language should treat memory as a typed, managed resource — not leave every program to hand-roll truncation, summarization, and retrieval.
- **Research/source:** MemGPT (Packer et al., arXiv:2310.08560) — virtual context management: the OS virtual-memory analogy applied to LLM context (in-context "RAM" + out-of-context "disk", with the model managing paging); Generative Agents (Park et al., arXiv:2304.03442) — a memory stream with recency/importance/relevance retrieval and reflection-driven summarization.
- **Maps to:** Memory tiers as types: `ephemeral` (current context), `session` (durable, retrievable), `longterm` (summarized, indexed). A `remember`/`recall` primitive with typed schemas; a summarization hook the compiler can invoke when a tier fills; context-window accounting in the budget system (N3).
- **Why for THIS language:** Context is a resource, and AI lang's design is about making resources explicit (effects, budgets, manifests). Memory is the third resource, after money and side effects.
- **Size:** M

### N6. Probabilistic programming — `sample` / `observe` primitives
- **The need:** AI programs reason under uncertainty (sensor noise, model confidence, ambiguous input). A language for AI should let programs express distributions and condition on evidence, instead of bolting probability on as a library afterthought.
- **Research/source:** Church (Goodman et al., UAI 2008) — the first universal probabilistic programming language, with `sample`/`query` over arbitrary programs; Gen (Cusumano-Towner et al., PLDI 2019) — programmable inference: custom inference strategies (importance sampling, MCMC, variational) as first-class programs; Pyro (Bingham et al., JMLR 2019) — deep probabilistic programming on PyTorch; Stan (Carpenter et al., JSS 2017) — Hamiltonian Monte Carlo for Bayesian models.
- **Maps to:** A `Dist<T>` type and `sample`/`observe` primitives, with the compiler lowering to an inference backend (start with importance sampling; add MCMC later). `infer<T>` and `sample` compose: the model's confidence becomes a distribution the program can reason about.
- **Why for THIS language:** This is a long-term differentiator, not a day-one feature. AI lang's static types make distributions checkable (a `Dist<Int>` is not a `Dist<Float>`), which dynamically-typed PPLs cannot do. But it is a large effort — schedule it after the core agent features.
- **Size:** L

### N7. Algebraic effects and handlers for LLM calls
- **The need:** LLM calls are effects with many possible interpretations: live call, cached replay, mocked response for testing, dry-run for cost estimation. The language should let a program declare the effect once and choose the interpretation at the boundary — not hard-code the backend.
- **Research/source:** Koka (Leijen, 2014) — row-polymorphic effect types with handlers; Plotkin & Pretnar's algebraic effects and handlers (the theoretical foundation); Dex (Paszke et al., "Getting to the Point", ICFP 2021) — effect system for array programming with typed effects.
- **Maps to:** Formalize `infer` as an effect. Handlers provide the interpretation: `live`, `cached`, `mocked`, `dryrun`. The existing effect checker is extended to effect rows, so a function's signature lists exactly which effects it performs, and handlers must cover them. Testing (N8) and cost estimation (N3) both become handler applications.
- **Why for THIS language:** AI lang already has an effect checker — this is the principled completion of it. It turns the effect system from a safety feature into the language's central abstraction: every LLM interaction is an effect, and every effect is interpretable.
- **Size:** M

### N8. Evaluation and testing for nondeterministic programs
- **The need:** A program whose behavior depends on an LLM cannot be tested with ordinary assertions. The language needs statistical assertions, recorded traces, and eval harnesses — otherwise "it works on my machine" is the only test story.
- **Research/source:** HELM (Liang et al., arXiv:2211.09110) — holistic evaluation of language models across scenarios, metrics, and measurements; DSPy (Khattab et al., arXiv:2310.03714) — declarative LM programs with teleprompters that optimize prompts against metrics; the eval-harness pattern (deterministic replay of recorded traces, metric thresholds, regression suites).
- **Maps to:** An `eval` block: declares a scenario, a metric (exact match, semantic similarity, human rubric), and a threshold. `assert` gains statistical forms (`assert p(success) >= 0.9 over 50 runs`). The runtime records traces (prompt, response, seed, model) so evals replay deterministically from the manifest. `aic test` runs the eval suite; `aic eval` reports metric trends.
- **Why for THIS language:** The auditable manifest already records what happened — evals are the natural consumer of that record. And the self-evolving loop cannot judge its own output without evals: this is the loop's quality gate.
- **Size:** M

### N9. Provenance and auditability — per-call receipts
- **The need:** When an AI program makes a decision, someone must be able to answer: which model, which prompt, which data, which tools, at what cost, with what seed. This is a legal requirement in some jurisdictions and a debugging requirement everywhere.
- **Research/source:** W3C PROV (the standard provenance data model — entities, activities, agents, derivations); OpenTelemetry GenAI semantic conventions (standard telemetry attributes for LLM calls: model, tokens, prompt/response); EU AI Act Article 12 (record-keeping obligations for high-risk AI systems — logs must be kept automatically).
- **Maps to:** Extend the auditable manifest to per-call receipts: model id, prompt hash, response hash, seed, token counts, cost, tool calls made, timestamps. Receipts are append-only and hash-chained (each receipt includes the previous receipt's hash), so the manifest is tamper-evident. `aic audit <program>` renders a human-readable report from the manifest.
- **Why for THIS language:** Auditable manifests are already a design pillar — this is the completion of it. It is also what makes AI lang defensible for regulated industry modules (Part E): a finance or health module written in AI lang can prove what its models did.
- **Size:** S/M

### N10. Differentiable programming
- **The need:** Training, fine-tuning, and gradient-based optimization are AI's core numerical workload. A language for AI should express gradients as a first-class operation, not force users out to a Python library.
- **Research/source:** Dex (Paszke et al., "Getting to the Point", ICFP 2021) — automatic differentiation as a language feature with an effect system, designed from the start for AD; Zygote (Innes et al., arXiv:1907.07587) — source-to-source AD for Julia, differentiating arbitrary code including control flow.
- **Maps to:** A `grad` operator over pure functions and a `Tensor` type with shape-checked operations. The compiler generates the derivative (reverse-mode AD) alongside the function. Start with scalar/vector AD; full tensor support is a later phase.
- **Why for THIS language:** This is a long-term, large item — and it overlaps with what Mojo and Dex already do well. AI lang should take the *idea* (grad as a primitive) but not try to out-compete Dex on numerical performance. Priority is low until the agent features are done.
- **Size:** L

### N11. Formal verification of AI-generated code
- **The need:** The loop generates code. Generated code needs checking beyond tests — and the most powerful check is a proof that it satisfies its contract. Verification turns "the tests pass" into "this property always holds."
- **Research/source:** Dafny (Microsoft Research) — a verification-aware language with pre/postconditions discharged by the Z3 SMT solver; DafnyPro, MAGS, and AxDafny (2026 arXiv papers) — LLM-guided Dafny proof generation and repair; Design by Contract (Meyer, Eiffel, 1986) — the contract as the specification unit (see also G3).
- **Maps to:** Contracts on functions (`requires`/`ensures`, see G3) plus a verifier-guided repair loop: when the loop generates code, the verifier checks it against its contract; on failure, the counterexample is fed back to the model as a repair prompt. The loop's own output is the first consumer of this feature.
- **Why for THIS language:** The self-evolving loop is an AI generating code. A language that generates its own code and cannot verify it is flying blind. This is the loop's correctness gate, complementing evals (N8, the quality gate).
- **Size:** L

### N12. Sandboxing and safety for generated and executed code
- **The need:** AI-generated code must run somewhere, and that somewhere must be contained. A language for AI agents needs a sandbox story: capability-scoped execution with no ambient authority.
- **Research/source:** WebAssembly sandboxing (linear memory isolation, capability-based WASI); microVM and container hardening for agent execution; OWASP LLM08 (excessive agency) and ASI05:2026 (agent sandboxing guidance) — the security community's current framing of agent containment.
- **Maps to:** A `sandbox` effect: code inside a sandbox block runs with an explicit capability set (no filesystem, no network, or a named subset). The compiler enforces the capability set statically where possible (effect system) and the runtime enforces it dynamically (WASM or process isolation). Generated code from `infer` is sandboxed by default until it passes verification (N11) or an explicit trust declaration.
- **Why for THIS language:** The effect system is already a capability story in embryo — the sandbox makes it concrete. And the closed loop itself runs generated code: this is the feature that keeps the loop from being a footgun.
- **Size:** M

### N13. Multi-agent communication — session types
- **The need:** When agents talk to each other, the conversation has a protocol: who speaks when, what messages are legal at each step. Session types make the protocol checkable at compile time, so protocol violations are type errors, not runtime failures.
- **Research/source:** Session types: Honda (1993) — the original proposal; Honda, Vasconcelos & Kubo (1998) — language primitives for session types; Honda, Yoshida & Carbone (POPL 2008 / JACM 2016) — multiparty session types, generalizing binary sessions to N-party protocols; choreographic programming (Carbone & Montesi) — writing the global protocol and projecting it to per-participant code.
- **Maps to:** A `protocol` declaration: a multiparty session type describing the message sequence between agents. Each agent's code is type-checked against its projection of the protocol. The runtime enforces the protocol for agents written in other languages (via the interop layer, Part D).
- **Why for THIS language:** AI lang is becoming the hub language for multi-language, multi-agent systems. Session types are the type-level story for that hub role — they are to agent communication what `infer<T>` is to LLM calls.
- **Size:** M/L

### N14. Self-improving compilation — DSPy-style optimization
- **The need:** Prompts are programs, and programs can be optimized. The compiler should be able to improve its own prompts against eval metrics — bootstrapping demonstrations, selecting few-shot examples, tuning instructions — instead of freezing the first prompt that works.
- **Research/source:** DSPy (Khattab et al., arXiv:2310.03714) — declarative LM programs with teleprompters: optimizers that compile a program by bootstrapping demonstrations and tuning prompts against a metric.
- **Maps to:** An `aic optimize` mode: given an eval suite (N8), the compiler runs a teleprompter-style optimization over the program's prompts — generating demonstrations from successful traces, pruning failing examples, and rewriting instructions. The optimized prompts are stored as compiler artifacts, versioned alongside the source.
- **Why for THIS language:** This is the loop eating its own cooking: the self-evolving loop's programs get better the more they run. It depends on N8 (evals) and N9 (traces), so it comes after both.
- **Size:** L

### N15. Multi-call optimization — batching, caching, KV reuse
- **The need:** LLM inference is expensive, and naive programs waste most of it: re-sending the same prefix, re-running the same prompt, serializing calls that could batch. The compiler and runtime should optimize across calls the way a database optimizes across queries.
- **Research/source:** SGLang (Zheng et al., arXiv:2312.07104, NeurIPS 2024) — RadixAttention: a radix tree over the KV cache that reuses shared prefixes across requests, plus request batching and constrained-decoding FSMs.
- **Maps to:** A runtime inference layer with prefix caching (RadixAttention-style), automatic batching of independent `infer` calls, and a persistent response cache keyed by (model, prompt hash, parameters). The compiler marks independent calls for batching; the cache is recorded in the manifest so replays are auditable.
- **Why for THIS language:** This is a performance feature, not a correctness one — so it comes late. But it directly reduces the loop's operating cost (N3 budgets go further), and it is the kind of optimization only a compiler can do well.
- **Size:** M/L

---

## Part B — Lessons from existing AI-oriented languages and systems

For each system: the one or two design ideas worth stealing, and the ones to avoid.

| System | Steal | Avoid |
|---|---|---|
| **Mojo** (Modular; 1.0 released Aug 11, 2026; compiler open-sourced Aug 18, 2026) | Python-compatible syntax with systems-level performance; ownership/borrowing for zero-cost abstractions; MLIR-based compilation. | Don't try to be a GPU-kernel language — that is Mojo's problem, not AI lang's. Don't chase Python compatibility; AI lang's C-syntax and static types are the design. |
| **Dex** (Paszke et al., ICFP 2021) | AD as a language primitive; effect system co-designed with differentiation; index-set types for tensors. | Don't adopt Dex's functional-only style wholesale — AI lang is imperative/C-syntax. Don't build a tensor compiler before the agent features exist. |
| **Gen** (Cusumano-Towner et al., PLDI 2019) | Programmable inference: inference strategies as first-class programs; generative function combinators. | Don't build a full PPL before the core is done (see N6 — schedule late). |
| **Pyro** (Bingham et al., JMLR 2019) | Effect-handler-style inference (poutine handlers) — the same handler idea as N7, applied to probability. | Don't embed in a host language (Python) — AI lang is standalone. |
| **Stan** (Carpenter et al., JSS 2017) | A small, declarative modeling language with a serious inference engine behind it; the "little language for one job" discipline. | Don't adopt Stan's compile-to-C++-only model; AI lang targets multiple backends. |
| **Church** (Goodman et al., UAI 2008) | Universal probabilistic programming: `sample`/`query` over arbitrary programs. | Don't adopt Lisp syntax or homoiconicity — contradicts the C-syntax design. |
| **LMQL** (Beurer-Kellner et al., PLDI '23) | Constrained decoding with follow maps; the query-language framing of LLM interaction; cost savings from pruning. | Don't build a separate query language — fold constraints into `infer<T>` (N1). |
| **Guidance** (Microsoft) | Token-level control (`select`, `gen`); grammar-constrained generation; the handlebars-template pattern for prompts. | Don't make the user write templates by hand — generate them from types. |
| **SGLang** (Zheng et al., NeurIPS 2024) | RadixAttention prefix caching; compressed FSMs for structured output; the runtime as an optimization layer. | Don't build a serving engine — AI lang is a language, not a server. Borrow the caching/batching ideas for the runtime (N15). |
| **DSPy** (Khattab et al., arXiv:2310.03714) | Declarative LM programs; teleprompters that optimize prompts against metrics; signatures as typed interfaces. | Don't make prompts invisible — AI lang's manifests must record exactly what was sent (N9). DSPy's abstraction can hide the prompt; AI lang must not. |
| **LangGraph** (LangChain) | Graph-based orchestration with explicit state; checkpoints and resumability; human-in-the-loop interrupts as a primitive. | Don't build a framework — build language primitives (N4). Frameworks can't be type-checked; language features can. |
| **AutoGen / Microsoft Agent Framework** | Multi-agent conversation patterns; the "agents as conversable entities" model. | AutoGen itself is in maintenance mode — don't copy its API. Take the conversation pattern, implement it with session types (N13). |
| **MemGPT** (Packer et al., arXiv:2310.08560) | The virtual-memory analogy for context management; the model managing its own paging. | Don't let the model manage memory invisibly — AI lang's memory tiers (N5) must be typed and auditable. |
| **Outlines** (Willard & Louf, arXiv:2307.09702) | Regex/CFG-constrained generation via finite-state index; the "structured generation as a library" pattern. | Don't depend on a Python library for a core primitive — the constraint machinery belongs in the compiler/runtime (N1). |

---

## Part C — AI lang as liaison: developing the other CIOS languages

**The role:** AI lang becomes the hub language for language development in the CIOS project. It assists in developing Skynet, Seal, Reptilian, and the rest — not by replacing them, but by providing the tooling, code generation, diagnostics, and orchestration that every language needs and no language should reimplement alone.

### L1. Grammar and AST tooling — parse trees as first-class values
- **The need:** To develop other languages, AI lang programs must be able to read, analyze, and transform those languages' source code. That requires grammars and ASTs as first-class values, not string manipulation.
- **Research/source:** Rascal (Klint, van der Storm & Vinju, CWI, SCAM 2009) — a meta-programming language built on the EASY paradigm (Extract-Analyze-SYnthesize): parse any language, analyze the tree, synthesize new code; Spoofax (Visser et al.) — SDF3 for syntax definition, with declarative grammar composition.
- **Maps to:** A `grammar` declaration that defines a language's syntax (or imports an existing grammar), producing typed parse-tree values; pattern matching over trees; tree-rewriting primitives. The first grammars to define: AI lang's own, Skynet's, Seal's, Reptilian's (via its Rust grammar).
- **Why for THIS language:** This is the foundation of the liaison role — without it, AI lang can only manipulate other languages as text, which is what every LLM already does badly. Typed trees are the difference between a language workbench and a chatbot.
- **Size:** L

### L2. Multi-stage programming — typed code generation
- **The need:** Code generation must be type-checked. Generating code as strings means the errors appear in the generated program, far from the generator. Staged programming makes the generator's output type-checked at generation time.
- **Research/source:** MetaOCaml (Taha) — multi-stage programming with brackets (`<e>`), escape (`~e`), and run (`!e`); the guarantee is that generated code is well-typed by construction. The broader multi-stage programming literature (Taha & Sheard).
- **Maps to:** A `Code<T>` type: a quoted, typed code fragment. `quote`/`splice`/`run` primitives. The Solidity emitters (already in AI lang) are rewritten as staged generators, so a malformed contract is a compile error in the generator, not a runtime failure in the emitted code.
- **Why for THIS language:** AI lang already generates code (TypeScript output, Solidity emitters). Staging is the principled version of what it already does — and it is the mechanism by which the loop generates code for other languages safely.
- **Size:** M

### L3. Cross-language code generation
- **The need:** One specification should generate code in many languages: a data model becomes a Skynet struct, a Seal type, a Reptilian struct, and a TypeScript interface. Today each language's generator is a separate, drifting implementation.
- **Research/source:** MPS (JetBrains) — generator rules that transform between languages, with composable language definitions; Spoofax/Stratego — programmable term rewriting for cross-language transformation; mbeddr (MPS-based C extensions) — the proof that language composition works for systems code.
- **Maps to:** A `generate` primitive: given a specification (a data model, an API, a protocol) and a target language, produce typed output in that language. Target backends are written as staged generators (L2) over the target's grammar (L1). The first targets: Skynet C codegen (job #372 already built the backend), Seal, Reptilian.
- **Why for THIS language:** This is the liaison role made concrete: AI lang is where a cross-language specification lives, and the other languages are targets. It also directly serves the industry-modules goal (Part E) — one module specification, many language implementations.
- **Size:** M (after L1/L2)

### L4. Shared diagnostics and language servers
- **The need:** Every CIOS language needs editor support (errors, completions, go-to-definition). Building N editors × M languages is the M×N problem; the Language Server Protocol reduces it to M+N. But the diagnostics themselves should also be shared: one error model, one format, one rendering.
- **Research/source:** Language Server Protocol (Microsoft, with Red Hat and Codenvy; announced June 27, 2016) — JSON-RPC protocol separating language intelligence from the editor; Rascal's LSP-based VS Code extensions — proof that a meta-programming language can generate language servers from language definitions.
- **Maps to:** A shared diagnostic model in AI lang (severity, code, span, message, fix-it suggestions) used by every CIOS language's compiler; an LSP hub written in AI lang that serves all CIOS languages from one process, with per-language backends. `aic lsp` starts the hub.
- **Why for THIS language:** Diagnostics are where a language's quality is felt. A shared model means a fix in one language's error reporting improves all of them — and it means AI lang's own tooling (formatter, linter) plugs into every editor for free.
- **Size:** M

### L5. Multi-language build and test orchestration
- **The need:** A change to a shared specification (or to AI lang itself) must rebuild and retest every affected language. Today each language has its own build, its own test runner, and no shared dependency graph.
- **Research/source:** Bazel (Google) — hermetic, cached, dependency-graph builds; Pants and Please (Buck2) — dependency inference (the build tool discovers what depends on what, instead of requiring hand-authored build files); the polyglot build problem as framed by all three: one graph, many languages.
- **Maps to:** `aic build` becomes a multi-language orchestrator: it reads a workspace manifest listing all CIOS languages, infers the dependency graph (from imports and generation dependencies), builds in topological order with caching, and runs each language's test suite. Cross-language parity tests (job #360 / X2) run here.
- **Why for THIS language:** The loop develops many languages at once. Without a shared build, every cross-language change is a manual coordination exercise. This is the operational backbone of the liaison role.
- **Size:** M

### L6. Language definition DSLs
- **The need:** Defining a new CIOS language should be a declarative act — grammar, scoping rules, type rules, semantics — not a hand-written compiler. The workbench should generate the lexer, parser, checker, and IDE support from the definition.
- **Research/source:** Spoofax meta-languages: SDF3 (syntax), NaBL2/Statix (name binding and type checking via scope graphs), DynSem (dynamic semantics); the language-workbench literature (Erdweg et al.) on declarative language definition.
- **Maps to:** An AI-lang DSL for defining languages: `language` blocks containing grammar, scope rules, and type rules, from which the workbench generates a parser, a checker, and an LSP backend (L4). The first language defined this way: a small DSL for the CIOS project itself (e.g. a manifest or pipeline language), to prove the machinery before redefining a full language.
- **Why for THIS language:** This is the long-term payoff of the liaison role — AI lang doesn't just help develop languages, it *defines* them. But it is the largest item in Part C; it comes after L1–L5 prove the machinery.
- **Size:** L

### L7. Composable language extension
- **The need:** Languages should be extendable by embedding fragments of other languages — a SQL query inside AI lang, a Skynet kernel snippet inside a Reptilian program — without grammar conflicts or string escaping.
- **Research/source:** MPS (JetBrains) — projectional editing and composable languages: language fragments compose because they are ASTs, not text; SugarJ (Erdweg et al.) — library-based syntactic extension of Java, with composable grammars.
- **Maps to:** An `embed` mechanism: a language fragment (typed, parsed by its own grammar) embedded in an AI lang program, with the fragment's type checked by its own checker and the result lowered through the interop layer (Part D). Start with one embedding (e.g. SQL or a config DSL) to prove the mechanism.
- **Why for THIS language:** This is the most ambitious liaison feature — and the most easily deferred. It depends on L1 (grammars), L2 (staging), and Part D (interop). Schedule it last in Part C.
- **Size:** L

---

## Part D — Inter-language communication

**The goal:** programs in different CIOS languages call each other and exchange data. AI lang is the liaison, so it defines the interop layer — but every language joins it on equal terms.

### I1. Shared ABI / FFI layer — the C ABI as lingua franca
- **The need:** The lowest common denominator for calling between compiled languages is the C ABI: functions, structs, and pointers with a stable calling convention. Every CIOS language that compiles to native code must speak it.
- **Research/source:** FFI/ABI design literature; the C ABI as the de facto interop standard (used by Rust, Go, Swift, Zig, and every other modern systems language for cross-language calls).
- **Maps to:** An `extern` declaration in AI lang (and equivalent in Skynet, Seal, Reptilian) for calling C-ABI functions; a shared header/spec format for the ABI surface of each language's runtime; a conformance test suite that verifies each language can call and be called.
- **What it means for AI lang:** AI lang defines the ABI spec and the conformance tests. For other languages: Skynet (C backend) gets it nearly free; Seal (C backend) likewise; Reptilian (Rust) uses `extern "C"`; AI lang's TypeScript backend needs a WASM or NAPI bridge (see I2).
- **Size:** M

### I2. IDL-first interfaces — the WebAssembly component model
- **The need:** Raw FFI is unsafe (no types, no memory safety across the boundary). An Interface Definition Language (IDL) lets languages exchange typed values safely, with the boundary enforced by the runtime.
- **Research/source:** WebAssembly component model + WIT (WebAssembly Interface Types); Preview 2 stabilized January 2024; WIT defines records, variants, and resources; the canonical ABI lowers them to core WASM; wit-bindgen generates bindings per language; components are shared-nothing isolated by default.
- **Maps to:** A `.wit`-style IDL in AI lang: interface definitions that generate bindings for each CIOS language (via wit-bindgen where available, hand-written generators where not). Components run in a WASM runtime for isolation; the component model is the *safe* interop path, complementing the raw FFI path (I1).
- **What it means for AI lang:** AI lang authors the IDL and the binding generators. For other languages: each gets a WASM target (Reptilian/Rust has one natively; Skynet/Seal C code compiles to WASM via clang; AI lang's TypeScript backend targets WASM via its own compiler work).
- **Size:** M/L

### I3. Zero-copy data exchange — Arrow and Cap'n Proto
- **The need:** Passing large data (tables, tensors, market-data streams) between languages by serializing and copying is wasteful. Shared-memory layouts let languages exchange data without copying.
- **Research/source:** Apache Arrow — a columnar in-memory format with a C Data Interface for zero-copy exchange, plus IPC and Flight (a gRPC-based data transport); Cap'n Proto — zero-copy serialization with promise pipelining and object-capability RPC (contrast: protobuf requires a parse step; FlatBuffers is zero-copy but lacks Cap'n Proto's RPC story; SBE is fixed-schema and finance-oriented).
- **Maps to:** An Arrow-based data layer for tabular/tensor data shared between languages (the Kraken engine's market data is the first consumer); Cap'n Proto for RPC-style calls where zero-copy matters. AI lang provides typed wrappers over both, generated from the IDL (I2).
- **What it means for AI lang:** AI lang defines the shared data layouts and generates the accessors. For other languages: each gets an Arrow/Cap'n Proto binding (Rust and C both have mature libraries).
- **Size:** M

### I4. Message-passing runtime — actors
- **The need:** Not all interop is a function call. Long-lived, concurrent components (a trading engine, a multi-agent system) communicate by messages. The interop layer needs a message-passing runtime with supervision and location transparency.
- **Research/source:** Actor model (Hewitt, 1973); Erlang/BEAM and OTP — the reference implementation: lightweight processes, mailboxes, supervisors, "let it crash"; Akka (JVM actors); Pony reference capabilities (Clebsch et al., 2015) — data-race-free actors with shared memory; NVLang typed actors (arXiv:2512.05224) — session-typed actors.
- **Maps to:** An actor runtime shared by all CIOS languages: actors with typed mailboxes, supervision trees (OTP-style), and location-transparent addressing (an actor can live in any language's runtime, or on another machine). Session types (N13) describe the protocols actors speak.
- **What it means for AI lang:** AI lang defines the actor model and the protocol types. For other languages: each runtime implements the actor protocol (Skynet/Seal via their C runtimes; Reptilian via a Rust actor library or a new implementation).
- **Size:** L

### I5. Shared type system / value model — the GraalVM approach
- **The need:** The deepest form of interop is a shared value model: a value created in one language is usable in another without conversion. GraalVM's polyglot protocol shows how: languages implement a common interop protocol (messages for reading, writing, calling, iterating), and no language needs to know about any other.
- **Research/source:** GraalVM / Truffle polyglot interop protocol (Oracle Labs) — a standardized message protocol (isExecutable, readMember, execute, etc.) that lets languages interoperate without pairwise knowledge; the key insight is that the protocol is small and language-agnostic.
- **Maps to:** A CIOS interop protocol modeled on Truffle's: a small set of messages every language's values implement. AI lang provides the protocol definition and the conformance tests; each language implements the protocol for its value types. This is the long-term goal — I1–I4 are the pragmatic steps toward it.
- **What it means for AI lang:** AI lang is the protocol's author and the hub that mediates values it doesn't own. For other languages: implementing the protocol is a bounded, testable task per language.
- **Size:** L

### I6. RPC layer — protobuf / gRPC
- **The need:** For network-distributed components, the interop layer needs an RPC story: service definitions, generated stubs, streaming, and versioning.
- **Research/source:** Protocol Buffers and gRPC (Google) — the industry-standard IDL + RPC framework; versioning discipline (never reuse field numbers, additive changes only) as documented in the protobuf style guides.
- **Maps to:** Service definitions in the IDL (I2) generate gRPC stubs for each language. AI lang provides the generator; each language gets a client/server runtime (or reuses an existing one via FFI, I1).
- **What it means for AI lang:** AI lang is the service-definition author. For other languages: mostly a matter of adopting existing gRPC libraries.
- **Size:** M

### Note: what the Kraken trading-engine port demands from a compiled language
The downstream application the languages are building toward is a port of the Kraken bot engine to the compiled CIOS language system. A trading engine is a demanding target, and it constrains what the languages must provide:
- **Networking:** WebSocket clients for market-data streams, REST clients for order execution, with reconnect/backoff and heartbeat handling. The language needs a real async runtime (see G1) — not callbacks.
- **JSON:** Market-data feeds are JSON, and the JSON parse is on the hot path. The language needs a fast JSON parser (the orjson/msgspec lesson: parsing speed is a feature, not an afterthought) and typed JSON decoding (parse directly into typed structs, with errors, not into untyped maps).
- **Math and statistics:** Order-book math, moving averages, volatility, position sizing. The language needs a math/statistics stdlib (see Part E) and a decimal/money type — floating point is not acceptable for money.
- **Async and concurrency:** Market data arrives concurrently with order execution and risk checks. The language needs structured concurrency (G1) and a deterministic way to test concurrent code.
- **Deterministic replay and backtesting:** The engine must replay recorded market data deterministically to validate strategies. The language needs a record/replay story (see G9) and a time abstraction that can be virtualized (no direct calls to the wall clock in strategy code).
- **Low latency in the hot path:** No GC pauses in the order path; deterministic memory behavior. This is the argument for the ownership/borrowing model (G2) in the compiled backends.
- **Risk checks as contracts:** Position limits, order-size limits, and kill switches are safety invariants. They should be contracts (G3) enforced by the type system and the runtime, not comments in the code.
- **Protocol support:** FIX protocol (the finance industry's wire protocol) is a later module (Part E); the WebSocket/REST path comes first.
- This note is a requirements list, not a schedule. The port itself is a future goal — the languages must be ready before it starts, and the live paper bot keeps running untouched until then.

---

## Part E — Growing industry modules

**The goal:** the CIOS languages grow module libraries equivalent to what other ecosystems have, for industry verticals — finance, health, IoT, data, and others. The lesson from every successful ecosystem is that the modules matter more than the language: Python won on NumPy and pandas, not on syntax.

### M1. Package and module system with a registry
- **The need:** Modules need a distribution story: names, versions, dependencies, and a registry to fetch them from. Without one, every project vendoring code by hand, and no ecosystem forms.
- **Research/source:** How real ecosystems grew: PyPI (Python Package Index) + pip; crates.io + Cargo (Rust) — sparse index, SHA-256 content hashes in the lockfile, Sigstore/OIDC trusted publishing; npm registry + npm (JavaScript) — the largest registry, and the cautionary tale (install scripts on by default until npm v12, July 8, 2026; the axios 1.14.1 compromise of March 31, 2026, which reached every `^1.13.5` range). Semantic Versioning (MAJOR.MINOR.PATCH) as the compatibility contract; lockfiles (Cargo.lock, package-lock.json) as the reproducibility mechanism; Go's minimal version selection (MVS) as the deterministic alternative to newest-wins resolution.
- **Maps to:** A module system for AI lang (and, via the interop layer, for all CIOS languages): a manifest format (dependencies, versions, features), a resolver (semver ranges + lockfile), and a registry — starting as a local/git-based registry inside the CIOS project, growing to a hosted registry later. Security lessons baked in from day one: no install scripts, hash-pinned lockfiles, signed publishes.
- **Why for THIS language:** AI lang's auditable manifests already record provenance; the package system extends that to dependencies. A module's manifest records exactly which versions it was built and tested against — the audit story and the package story are the same story.
- **Size:** M/L

### M2. FFI to reuse existing libraries — don't rewrite the world
- **The need:** No ecosystem grows by rewriting everything. The fastest way to get a crypto library, an HTTP client, or a JSON parser is to bind an existing C or Rust library and wrap it in a typed, idiomatic API.
- **Research/source:** The FFI pattern as practiced by every successful ecosystem: Python's ctypes/CFFI, Rust's bindgen, Go's cgo, Node's NAPI. The binding-generator pattern: parse the C header, generate the typed wrapper.
- **Maps to:** An FFI binding generator in AI lang (built on L1 grammars for C headers and L2 staging for the generated wrappers): given a C header, generate a typed AI-lang module. The first bindings: a JSON parser, an HTTP client, a crypto library (libsodium or equivalent), a WebSocket client.
- **Why for THIS language:** This is how the module library grows fast enough to matter. The loop writes the generator once, then generates dozens of bindings — and the staged generation (L2) means the bindings are type-checked.
- **Size:** M

### M3. Stdlib design — batteries included, in layers
- **The need:** A language's stdlib is its first module library. It must be layered (core → I/O → network → domain) so that small programs don't pay for what they don't use, and so that the compiled backends can include only what's needed.
- **Research/source:** Python's stdlib ("batteries included") and its lesson — a large stdlib accelerates adoption but becomes a maintenance burden (the "dead batteries" problem); Go's stdlib — small, focused, and deliberately boring; Rust's std/core split — `core` for freestanding targets, `std` for hosted ones.
- **Maps to:** A layered stdlib for AI lang: `core` (types, collections, math, strings — freestanding-safe), `io` (filesystem, console, time), `net` (HTTP, WebSocket, JSON), `ai` (the LLM primitives, tools, agents), `domain` (finance, health, etc., as separate modules, not in the stdlib). The freestanding/embedded constraint matters: Skynet targets kernels, so the `core` layer must compile without an OS.
- **Why for THIS language:** AI lang's stdlib today is `io::println` and `io::print`. Growing it is the most concrete, most measurable work the loop can do — and every other item in this brief depends on having real libraries to build on.
- **Size:** M (ongoing)

### M4. Domain libraries by vertical — port the modules other ecosystems have
- **The need:** Each industry vertical has a canonical module set. The CIOS languages should build equivalents — not by copying code, but by matching the capability, with AI lang's type safety and auditability as the differentiator.
- **Research/source:** The canonical module sets: finance (NumPy/pandas for data, FIX engines, exchange connectors, TA-Lib for indicators); data/ML (scikit-learn, TensorFlow/PyTorch — the lesson is the *API shape*, not the implementation); web (HTTP frameworks, templating, ORMs); IoT/embedded (sensor drivers, MQTT, serial protocols); health (HL7/FHIR, DICOM — with the auditability story from N9 as the differentiator).
- **Maps to:** A module-porting workflow: for each target module, the loop (1) studies the original's API and semantics, (2) writes an AI-lang specification (types, contracts, docs), (3) implements it (natively or via FFI, M2), (4) ports the original's test suite as a parity check. The first vertical is finance (it serves the Kraken port): decimal money types, order-book structures, TA-style indicators, exchange connectors. The second is data (Arrow-based tables, CSV/JSON, statistics).
- **Why for THIS language:** This is Adam's explicit goal — "modules that other languages have, to solve tasks in other industries." The porting workflow is the loop's long-term job, and the finance vertical is the one with a real downstream consumer (the Kraken engine).
- **Size:** M per vertical (ongoing)

### M5. Docs, tests, and examples as first-class module content
- **The need:** A module without docs and tests is a liability. The ecosystems that last (Rust's docs.rs, Python's Read the Docs) treat documentation as part of the package, not an afterthought.
- **Research/source:** docs.rs (Rust) — every published crate gets generated documentation automatically; the Rust convention that doc examples are compiled and run as tests; Python's doctest tradition.
- **Maps to:** The module manifest (M1) requires docs, tests, and examples before a module can be published to the registry. Doc examples are compiled and run as part of the test suite. `aic doc` generates documentation from the module's source and contracts.
- **Why for THIS language:** The loop generates modules. Without a docs/tests requirement, it will generate undocumented, untested modules — and the ecosystem will be unusable. This is a small feature with an outsized effect on quality.
- **Size:** S

### M6. Versioning and compatibility policy
- **The need:** Modules evolve. Without a compatibility policy, every update breaks someone. The policy must be explicit, checkable, and enforced by the tooling.
- **Research/source:** Semantic Versioning (semver.org) — the MAJOR/MINOR/PATCH contract; Rust editions — the mechanism for evolving the language itself without breaking existing code (editions are opt-in per crate, with automated migration); Go's module-path versioning (`/v2`, `/v3` in the import path).
- **Maps to:** A semver policy enforced by the registry (M1): the tooling checks that a MINOR release adds no breaking changes (by comparing public APIs) and rejects a release that violates its own version bump. An edition mechanism for the language itself, modeled on Rust's, so the language can evolve without breaking the modules the loop has already written.
- **Why for THIS language:** The loop will write hundreds of modules over time. Without a compatibility story, the ecosystem rots from the inside. This is cheap to set up now and expensive to retrofit later.
- **Size:** S

---

## Part F — General programming problems: the loop's ongoing research agenda

This section is the seed of the loop's ongoing research agenda, not a one-off list. These are the problems programming-language research has been working on for decades. The CIOS languages should research them, develop solutions, and feed the results back into the languages — continuously, not once.

### G1. Concurrency and parallelism models
- **The problem:** Threads + shared memory + locks is the dominant model and the dominant source of concurrency bugs. The research community has produced better models; the CIOS languages should adopt the best of them.
- **Research/source:** Communicating Sequential Processes (Hoare, 1978, CACM) — processes communicating over channels, the foundation of Go's goroutines/channels and Rust's message passing; the actor model (Hewitt, 1973; Erlang/OTP) — see I4; structured concurrency (Sústrik, 2016; Smith, "Notes on structured concurrency, or: Go statement considered harmful", 2018; Trio nurseries; Kotlin coroutines; Swift 2021; Java JEP 543, targeted at JDK 28) — child tasks cannot outlive their parent scope, so leaks and orphaned tasks are structurally impossible; Pony reference capabilities (Clebsch et al., 2015) — data-race freedom by construction (see G2).
- **Maps to:** A concurrency model for the CIOS languages combining: channels (CSP-style) for communication, structured concurrency (nursery/task-scope blocks) as the *default* way to spawn work, and actors (I4) for long-lived concurrent components. No bare `go` statement, no fire-and-forget threads. The model is shared across languages via the interop layer.
- **Size:** L

### G2. Memory safety without GC pauses
- **The problem:** Garbage collection buys safety with unpredictable pauses — unacceptable in a trading engine's hot path, a kernel, or a real-time system. Manual memory management buys performance with use-after-free and double-free bugs. The research question is whether the compiler can prove safety without a runtime collector.
- **Research/source:** Rust ownership and borrowing — every value has one owner; borrows are either many-readers or one-writer; the borrow checker proves memory safety at compile time with no GC and no runtime cost; Pony reference capabilities (Clebsch et al., "Deny Capabilities for Safe, Fast Actors", 2015) — six capabilities (iso, val, tag, ref, box, trn) that statically guarantee data-race freedom, plus per-actor garbage collection with no stop-the-world pauses (ORCA protocol, 2017); region-based memory management (Tofte & Talpin; MLKit; Cyclone) — the earlier, less-known approach: allocate in regions, free the region, prove the lifetimes.
- **Maps to:** An ownership/borrowing model for the compiled CIOS backends (Skynet's C codegen, Reptilian's Rust target, AI lang's future native backend), modeled on Rust's but adapted to each language's syntax. Pony's reference capabilities are the alternative to study for the actor runtime (I4). The goal: the Kraken engine's hot path runs with no GC and no pauses, and the compiler proves it.
- **Size:** L

### G3. Formal verification and contracts
- **The problem:** Tests check examples; proofs check all cases. The gap between "the tests pass" and "this is correct" is where the expensive bugs live — especially in finance, where a bug is money.
- **Research/source:** Design by Contract (Meyer, Eiffel, 1986; *Object-Oriented Software Construction*, 1988/1997) — preconditions, postconditions, and invariants as first-class language constructs, with the Liskov connection (subclasses weaken preconditions, strengthen postconditions); Dafny (Microsoft Research) — contracts discharged by the Z3 SMT solver; SPARK (AdaCore) — a verifiable subset of Ada used in safety-critical systems; refinement types (Liquid Haskell, Vazou et al., 2014) — types annotated with logical predicates, checked by an SMT solver; C++26 contracts (P2900) — contracts arriving in a mainstream language.
- **Maps to:** Contracts in AI lang (and the other CIOS languages): `requires`/`ensures`/`invariant` on functions and types, checked at runtime by default and statically by an SMT-backed verifier when available. The verifier-guided repair loop (N11) is the first consumer. The Kraken engine's risk checks are expressed as contracts.
- **Size:** M (runtime contracts) / L (SMT verification)

### G4. Error handling
- **The problem:** Exceptions hide control flow; error codes are ignored; `null` is a billion-dollar mistake. The research consensus has moved toward making errors explicit in the type system.
- **Research/source:** Rust's `Result<T, E>` + `?` operator — errors as values, with ergonomic propagation; Zig's error sets — the set of errors a function can return is part of its type; algebraic effects (Koka; see N7) — errors as one effect among many, handled uniformly; the checked-exceptions debate (Java) — the cautionary tale: checked exceptions failed in Java because they didn't compose with higher-order functions.
- **Maps to:** A `Result<T, E>` type with `?`-style propagation in AI lang; error sets inferred by the compiler (the function signature lists the errors it can return); errors unified with the effect system (N7) so that "can fail with E" is an effect like any other. No `null` — use `Option<T>`.
- **Size:** S/M

### G5. Performance and zero-cost abstractions
- **The problem:** Abstractions should not cost performance. The principle — "don't pay for what you don't use" — is easy to state and hard to deliver; it requires the compiler to eliminate the abstraction at compile time.
- **Research/source:** Stroustrup's zero-overhead principle (C++) — what you don't use, you don't pay for; what you do use, you couldn't hand-code any better; Rust iterators — the canonical example: high-level iterator chains compile to the same machine code as hand-written loops (monomorphization + inlining); Mojo's ownership model for zero-cost Python-compatible abstractions.
- **Maps to:** A performance discipline for the CIOS compilers: monomorphized generics (no boxing, no runtime dispatch by default), aggressive inlining of small functions, and a benchmark suite that verifies the claim (an abstraction must compile to the same code as the hand-written equivalent, or the compiler is at fault). The first benchmarks: iterator chains, the order-book hot path, JSON parsing.
- **Size:** M (ongoing)

### G6. Distributed programming
- **The problem:** Programs that span machines face partitions, delays, and conflicting updates. The research question is how much consistency you can get without coordination — because coordination is what makes distributed systems slow and fragile.
- **Research/source:** Conflict-free Replicated Data Types (Shapiro, Preguiça, Baquero & Zawirski, INRIA RR-7506, January 2011; SSS 2011, LNCS 6976, pp. 386–400) — data types whose replicas converge deterministically without coordination, via state-based (CvRDT, join-semilattice) or operation-based (CmRDT, commuting operations) designs, under Strong Eventual Consistency; the CALM theorem (Hellerstein & Alvaro) — monotone programs are coordination-free, and coordination is needed exactly where monotonicity fails; Orleans virtual actors (Microsoft Research) — location-transparent actors with automatic lifecycle management.
- **Maps to:** A CRDT stdlib module (G-Counter, PN-Counter, OR-Set, LWW-Register, RGA sequence) for the CIOS languages, built on the actor runtime (I4); location-transparent actors (an actor address works the same whether the actor is local or remote); the CALM insight applied to the loop's own distributed work (the queue, the lang-sync).
- **Size:** M (CRDT stdlib) / L (full distributed runtime)

### G7. Incremental computation and reactivity
- **The problem:** Recomputing everything on every change is wasteful. Incremental computation reuses prior results when the input changes slightly; reactivity propagates changes through a dependency graph automatically.
- **Research/source:** Self-adjusting computation (Acar et al.) — programs that update their output incrementally when the input changes, with change propagation; Adapton (Hammer et al.) — demand-driven incremental computation; functional reactive programming (Elliott & Hudak, Fran) — time-varying values as first-class types; the spreadsheet as the original reactive program.
- **Maps to:** A reactive primitive for AI lang: time-varying values (`Signal<T>`) with automatic dependency tracking, used for dashboards, live data feeds, and the Kraken engine's indicator pipeline (an indicator recomputes only when its inputs change). Incremental compilation in `aic build` (L5) is the same idea applied to the build.
- **Size:** M

### G8. Gradual typing and migration
- **The problem:** Strict static typing is a barrier to quick scripts and prototyping. The research question is whether a language can offer both: dynamic convenience for exploration, static guarantees for production — with a safe migration path between them.
- **Research/source:** TypeScript — gradual typing at scale: `any` as the escape hatch, with strict mode as the goal; mypy (Python) — optional static typing for a dynamic language; Reticulated Python (Vitousek et al.) — the theory of gradual typing with blame tracking (when a type error occurs at a boundary, the system identifies which side is at fault).
- **Maps to:** A gradual-typing path for AI lang: an `any` type and a `dynamic` mode for scripts and exploration, with the compiler reporting (not erroring on) the dynamic sites, and a migration tool that infers types and tightens the program step by step. The strict core is never compromised — `any` is quarantined, and the manifest records where it is used.
- **Why for THIS language:** This is a deliberate tension with the static-typing design — and it belongs in the agenda *as* a tension. The loop should research it, prototype it, and let Adam decide whether the convenience is worth the complexity. Do not implement it without that decision.
- **Size:** M

### G9. Deterministic replay and time-travel debugging
- **The problem:** Concurrency bugs and nondeterministic failures are unreproducible by definition — unless the runtime records enough to replay them exactly. The research question is how to record cheaply and replay faithfully.
- **Research/source:** rr (Mozilla) — record-and-replay debugging for Linux: records a program's execution (syscalls, signals, scheduling) and replays it deterministically, enabling reverse execution; Erlang tracing — the BEAM's built-in tracing and the "let it crash, then inspect the trace" philosophy; deterministic simulation testing (as practiced by FoundationDB and TigerBeetle) — the entire system runs on a virtual clock with injected faults, making distributed bugs reproducible.
- **Maps to:** A record/replay runtime for the CIOS languages: the runtime records nondeterministic inputs (network, time, randomness, scheduling decisions) and replays them deterministically. The Kraken engine's backtester is the first consumer (replay recorded market data with a virtual clock). `aic replay <trace>` replays a recorded run.
- **Size:** L

### G10. Energy-aware and resource-aware programming
- **The problem:** Compute has a cost beyond money: energy, carbon, battery. The research question is whether the language can make energy a visible, budgeted resource — the same way AI lang already budgets tokens and dollars.
- **Research/source:** Energy-aware computing literature (energy as a first-class resource in scheduling and compilation); the green-software movement (Green Software Foundation) and energy measurement tooling; the connection to N3 (budgets) — energy is another budget dimension.
- **Maps to:** An energy budget dimension in the budget system (N3): programs declare an energy budget, the runtime measures (via RAPL counters or cloud-provider APIs where available), and the manifest records energy consumed alongside tokens and dollars. Start with measurement and reporting; enforcement comes later.
- **Why for THIS language:** This is the smallest, most speculative item in the agenda — included because it follows directly from AI lang's existing design (budgets + manifests). It is a research thread, not a near-term feature.
- **Size:** S (measurement) / M (enforcement)

---

## Part G — Not for this language

Ideas considered and rejected, with reasons. The loop should not pursue these unless Adam explicitly reopens them.

- **Dynamically typed core.** Contradicts the language's design. Static typing is the foundation everything else (effects, contracts, constrained generation) builds on. Gradual typing (G8) is the sanctioned compromise — and even that needs Adam's decision.
- **Python-style embedding (AI lang as a Python library).** AI lang is a standalone language. Embedding it in Python would make it a library, not a language, and would surrender the compiler, the effect system, and the manifest story to the host.
- **Projectional editing (MPS-style).** MPS composes languages by editing ASTs directly instead of text. It breaks the Unix/Git stack — no diffs, no grep, no plain-text tooling — and the CIOS project is text-first (git, GitHub, CI). Take MPS's generator and composition ideas (L3, L7); leave the editor.
- **A full probabilistic inference engine as the core.** Gen and Pyro are large systems. AI lang takes `sample`/`observe` and `Dist<T>` (N6) but does not try to be a PPL — the agent features come first, and the inference engine is a backend, not the language.
- **A GPU-kernel language (Mojo's core problem).** AI lang targets LLM orchestration, not kernels. If the project needs GPU compute, that is a Reptilian or Skynet problem (or an FFI call to an existing library), not an AI lang problem.
- **A blockchain VM as a runtime.** AI lang emits Solidity contracts (already a feature) but does not run a chain. The EVM is a target, not a runtime.
- **Visual / node-based programming.** Out of scope for a text language. The LSP hub (L4) gives editor support; a visual editor is a different product.
- **Lisp-style homoiconicity (Church's approach).** Code-as-data is powerful, but it contradicts the C-syntax design. Multi-stage programming (L2) provides typed code generation without giving up the syntax.
- **Chasing every new agent framework.** LangGraph, AutoGen, CrewAI, and their successors are libraries with short half-lives. AI lang builds language primitives (N4, N13) that outlive any framework — it does not clone their APIs.

---

## Part H — Suggested order (the loop's roadmap)

Dependencies are noted where they matter. Phase 0 is the foundation from the earlier survey (A1–A5); the rest follows from this brief.

### Phase 0 — Foundation (from the survey; do first)
- A1: `for`/`in` loops. A3: Int/Float split. A4: cross-module builds. A2: wire formatter + linter into `aic`/`npm test`. A5: fix/retire the `sol-emit` stub bodies. Seed the stdlib (`core` layer, M3).
- **Why first:** the loop cannot build advanced features on a language missing loops, modules, and numeric types. Everything below depends on this phase.

### Phase 1 — Make the core primitive trustworthy and affordable
1. **N1** constrained generation — `infer<T>` guarantees typed output.
2. **N3** budgets — cost/latency/token declarations and enforcement.
3. **N9** provenance — per-call receipts, hash-chained manifests.
- **Why this order:** N1 makes the primitive correct, N3 makes it affordable, N9 makes it auditable. Together they are the minimum viable AI language. N9 depends on nothing; N1 and N3 are independent of each other.

### Phase 2 — Agents
4. **N2** tool use — typed tools as effectful functions.
5. **N4** agent orchestration — the agent loop as a primitive.
6. **N5** memory — typed memory tiers.
7. **N7** effect handlers — live/cached/mocked/dry-run interpretations.
8. **N8** evals — statistical assertions and recorded-trace replay.
- **Why this order:** N2 and N4 are the agent features; N5 and N7 make them manageable; N8 is the quality gate the loop needs before it trusts its own agents. N7 depends on the existing effect checker; N8 depends on N9's traces.

### Phase 3 — Liaison
9. **L1** grammar/AST tooling. **L2** multi-stage programming. **L4** shared diagnostics + LSP hub. **L3** cross-language code generation. **L5** multi-language build orchestration.
- **Why this order:** L1 and L2 are the machinery; L4 is the most visible win (every language gets editor support); L3 and L5 are the operational payoff. L3 depends on L1+L2; L5 depends on L3 (generation dependencies feed the build graph). L6/L7 come later (Phase 5).

### Phase 4 — Interop
10. **I1** shared ABI/FFI. **I2** IDL + component model. **I6** RPC layer. **I3** zero-copy data exchange. **I4** actor runtime. **I5** shared value model.
- **Why this order:** I1 is the pragmatic baseline; I2 is the safe path; I6 and I3 are the network and data stories; I4 and I5 are the deep work. I2 depends on I1's conformance discipline; I4 depends on N13's session types (Phase 5) for protocol checking — the runtime can land first, the protocol types after.

### Phase 5 — Depth
11. **N13** session types. **N12** sandboxing. **N11** verification + repair loop. **N6** probabilistic programming. **N10** differentiable programming. **N14** self-improving compilation. **N15** multi-call optimization. **L6** language definition DSLs. **L7** composable extension.
- **Why this order:** N13 and N12 complete the agent story (protocols + containment). N11 is the loop's correctness gate and depends on G3's contracts. N6/N10 are the large research features. N14 depends on N8+N9. L6/L7 are the culmination of the liaison role.

### Phase 6 — Ecosystem and ongoing agenda
12. **M1** package system + registry. **M2** FFI binding generator. **M4** domain libraries (finance first, then data). **M5** docs/tests requirement. **M6** versioning policy.
13. **Part F** (G1–G10) as ongoing research threads, prioritized by need: G1 (concurrency) and G2 (memory safety) first — the Kraken port needs both; G3 (contracts) feeds N11; G4 (error handling) is small and can land early; G5–G10 follow as the loop's capacity allows.
14. **The Kraken port** begins only when the languages are ready: async runtime (G1), memory model (G2), contracts (G3), JSON/networking/math modules (M3/M4), deterministic replay (G9). The live paper bot keeps running untouched until the port is proven.

### The loop's operating rules (from this brief)
- Build in phase order; do not skip Phase 0.
- Every feature lands with tests, docs, and an eval where applicable (N8, M5).
- Every feature records its provenance (N9) and respects budgets (N3).
- When research and implementation disagree, the research wins — re-read the source, don't rationalize the shortcut.
- This brief is a living document: as the loop learns, it should append findings, correct mistakes, and add new research threads to Part F.

---

## Sources

- Acar et al. — self-adjusting computation (incremental computation).
- Bingham et al., "Pyro: Deep Universal Probabilistic Programming", JMLR 2019.
- Beurer-Kellner et al., "Prompting Is Programming: A Query Language for Large Language Models", arXiv:2212.06094, PLDI '23 (LMQL).
- Carbone & Montesi — choreographic programming.
- Carpenter et al., "Stan: A Probabilistic Programming Language", JSS 2017.
- Chen, Zaharia & Zou, "FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance", arXiv:2305.05176.
- Clebsch, Drossopoulou, Blessing & McNeil, "Deny Capabilities for Safe, Fast Actors", 2015 (Pony reference capabilities); ORCA protocol, 2017.
- Cusumano-Towner et al., "Gen: A General-Purpose Probabilistic Programming System with Programmable Inference", PLDI 2019.
- Dafny (Microsoft Research); DafnyPro, MAGS, AxDafny (2026 arXiv papers on LLM-guided Dafny verification).
- Elliott & Hudak — functional reactive programming (Fran).
- Erdweg et al. — language workbenches; SugarJ (library-based syntactic extension).
- Goodman et al., "Church: A Language for Generative Models", UAI 2008.
- Guidance (Microsoft) — token-level constrained generation.
- Hammer et al. — Adapton (demand-driven incremental computation).
- Hellerstein & Alvaro — the CALM theorem.
- Hewitt (1973) — the actor model.
- Hoare, "Communicating Sequential Processes", CACM 1978.
- Honda (1993) — session types; Honda, Vasconcelos & Kubo (1998); Honda, Yoshida & Carbone, POPL 2008 / JACM 2016 (multiparty session types).
- Innes et al., "A Differentiable Programming System to Bridge Machine Learning and Scientific Computing", arXiv:1907.07587 (Zygote).
- Khattab et al., "DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines", arXiv:2310.03714.
- Klint, van der Storm & Vinju — Rascal, SCAM 2009.
- Leijen — Koka (row-polymorphic effect types), 2014.
- Liang et al., "Holistic Evaluation of Language Models", arXiv:2211.09110 (HELM).
- Meyer, *Object-Oriented Software Construction*, 1988/1997 (Design by Contract, Eiffel).
- Mojo (Modular) — 1.0 released Aug 11, 2026; compiler open-sourced Aug 18, 2026.
- MPS (JetBrains) — projectional editing, composable languages; mbeddr.
- OpenTelemetry GenAI semantic conventions.
- OWASP LLM08 (excessive agency) and ASI05:2026 (agent sandboxing).
- Packer et al., "MemGPT: Towards LLMs as Operating Systems", arXiv:2310.08560.
- Park et al., "Generative Agents: Interactive Simulacra of Human Behavior", arXiv:2304.03442, UIST '23.
- Paszke et al., "Getting to the Point: Index Sets and Parallelism-Preserving Autodiff for Pointful Array Programming", ICFP 2021 (Dex).
- Plotkin & Pretnar — algebraic effects and handlers.
- Pony — reference capabilities; per-actor GC (ORCA).
- rr (Mozilla) — record-and-replay debugging.
- Shapiro, Preguiça, Baquero & Zawirski, "Conflict-Free Replicated Data Types", INRIA RR-7506, January 2011; SSS 2011, LNCS 6976, pp. 386–400.
- Smith, "Notes on structured concurrency, or: Go statement considered harmful", 2018; Sústrik (2016); Trio nurseries; Java JEP 543 (JDK 28).
- Spoofax (Visser et al.) — SDF3, NaBL2/Statix, Stratego, DynSem.
- Stroustrup — the zero-overhead principle (C++).
- Taha — MetaOCaml, multi-stage programming.
- Tofte & Talpin — region-based memory management.
- Vazou et al., Liquid Haskell (refinement types), 2014.
- Vitousek et al. — Reticulated Python (gradual typing).
- W3C PROV (provenance data model).
- WebAssembly component model + WIT (Preview 2, January 2024); wit-bindgen.
- Willard & Louf, "Efficient Guided Generation for Large Language Models", arXiv:2307.09702 (Outlines).
- Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models", arXiv:2210.03629, ICLR 2023.
- Schick et al., "Toolformer: Language Models Can Teach Themselves to Use Tools", arXiv:2302.04761.
- Zheng et al., "SGLang: Efficient Execution of Structured Language Model Programs", arXiv:2312.07104, NeurIPS 2024.
- Apache Arrow; Cap'n Proto; Protocol Buffers / gRPC; Bazel; Pants; Please/Buck2.
- EU AI Act, Article 12 (record-keeping).
- Semantic Versioning (semver.org); Cargo/crates.io; npm registry; PyPI.
- Language Server Protocol (Microsoft, Red Hat, Codenvy; June 27, 2016).
- NVLang typed actors, arXiv:2512.05224.

---

## Addendum — Reptilian long-term design direction (Adam, 2026-11-23)

This addendum is not part of the research brief above; it records a
design direction from Adam for the loop's later liaison work. It
creates no roadmap item and changes no phasing.

Adam's direction for the Reptilian language: it is meant to
shape-shift like a Reptilian and evolve ahead of the markets by
existing in another dimension; eventually to run on quantum systems
and beyond.

What this means for the loop's work:

- R1–R5 fixes come first. The Reptilian survey items (parser,
  tooling, and correctness fixes) are the precondition for everything
  else; the loop does not skip ahead to dimensional or quantum
  features.
- Do NOT start building quantum or dimensional-execution features now.
  No quantum backend, no dimensional runtime, no market-evolution
  machinery is in scope for the loop until Adam says so explicitly.
- The direction shapes the liaison role (Part C) and the interop
  layer (Part D): when AI lang helps develop Reptilian, it grows
  Reptilian toward adaptability (shape-shifting semantics,
  multi-target codegen, runtime reconfiguration) and toward
  execution models that are not tied to one machine or one
  dimension — the interop layer (I1–I6) is the seam where a
  future quantum/dimensional backend would attach.
- The general PL research track (Part F) is where the loop studies
  the underlying problems (G1 concurrency, G2 memory safety, G3
  verification, G6 distributed programming) whose solutions a
  shape-shifting, dimensionally-aware language would need.

Recorded 2026-11-23 at Adam's direction via the coordinator. The
Reptilian worker owns R1–R5; this loop carries the vision forward
only through the liaison role, when the roadmap reaches it.

Adam's underlying principle (same day): computer languages will
self-evolve — Reptilian evolves itself. That is the through-line of
the whole project: this closed loop is the mechanism (the language
developing itself), and the end state is all the CIOS languages
self-evolving and developing each other.
