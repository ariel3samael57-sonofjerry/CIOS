# Web4: Scope and Requirements

<!-- CIOS queue job #665 (LANG, S). Definition only; no implementation. -->
<!-- Web4 is research-only; a human decision is needed before any -->
<!-- implementation work begins. This document is that decision record -->
<!-- in draft form: it defines scope, not code. -->
<!-- Paper/design only. No mainnet, no wallets, no keys, no live trading. -->

## Summary

Web4, as used by the CIOS project, means the next step past Web3:
an agent-native, decentralised web in which autonomous AI agents —
not just human users with wallets — are first-class participants.
Where Web1 was read, Web2 was read/write, and Web3 added
read/write/own (user-held assets and identities), Web4 adds
read/write/own/act: software agents that perceive, decide, transact
and collaborate on behalf of principals, under explicit delegation,
across decentralised infrastructure. This document fixes that
definition, states what is in and out of scope for CIOS, and lists
the requirements the CIOS languages must satisfy before any Web4
implementation job is accepted.

## Definitions

## The terms, fixed

- **Web1 (read):** static documents, human readers.
- **Web2 (read/write):** platforms, user-generated content, centralised
  accounts and moderation.
- **Web3 (read/write/own):** user-held identity and assets
  (wallets, tokens, smart contracts), decentralised storage and
  compute — but the actor is still a human clicking, signing and
  approving each step.
- **Web4 (read/write/own/act):** autonomous agents act on behalf of
  principals — humans, organisations, or other agents — within
  bounds the principal set. The agent, not the human, performs the
  multi-step work; the human sets policy, delegates authority, and
  audits outcomes.

This is the CIOS definition. It deliberately does NOT mean "Web3
plus AI hype", "the metaverse", or "a new blockchain". If a proposal
uses the word Web4 to mean any of those, it is out of scope.

## Agent, principal, delegation

- **Agent:** a software system (a CIOS agent, a Reptilian/Skynet
  model driving tools, a Borg device controller) that perceives state,
  makes decisions and takes actions without step-by-step human input.
- **Principal:** the human or organisation on whose behalf an agent
  acts. Every agent action traces to a principal.
- **Delegation:** an explicit, bounded, revocable grant from a
  principal to an agent: what the agent may do, with what resources,
  up to what limits, until when. Delegation is a first-class object
  (not an implicit assumption), and it is revocable at any time.
- **Auditability:** every agent action is logged in a form the
  principal can inspect after the fact. An agent that cannot explain
  what it did, and under which delegation, is not a Web4 agent.

## Scope

## In scope for CIOS

1. **Agent identity and delegation in the CIOS languages.** Skynet,
   Seal, Reptilian, Borg and the AI language must be able to express:
   an agent's identity, a delegation grant and its bounds, and the
   audit record of actions taken under it. Language-level support
   (types, effects, or contracts — the language teams decide the
   mechanism) is the core Web4 deliverable.
2. **Agent-to-agent protocols.** Discovery, negotiation, and
   contracting between agents: how one CIOS agent finds another,
   agrees terms, and settles — with the agreement itself recorded,
   not just the outcome.
3. **Decentralised substrate (reuse, don't rebuild).** Identity
   (DIDs — see the Borg DID work), content addressing, and
   decentralised storage/compute are Web4 infrastructure. CIOS uses
   existing systems (IOTA/Tangle for Borg, IPFS-style addressing
   where it fits) rather than inventing new ones.
4. **Safety and policy as language features.** Spending limits,
   allow/deny lists, human-gate requirements, and kill switches
   expressed in the language and enforced by the runtime — the same
   safety-guard discipline CIOS already applies to trading (paper
   only, live switch, PaperGuard), generalised to all agent action.
5. **Research and prototypes, paper/testnet only.** Any Web4 prototype
   runs against testnets and mocks. No mainnet, no real wallets or
   keys, no real money — the same hard rules as the rest of CIOS.

## Out of scope

- A new CIOS blockchain, token, or coin. Web4 for CIOS does not
  require one, and none is authorised.
- A metaverse, virtual world, or 3D client.
- Any feature that lets an agent act without a principal, without a
  bounded delegation, or without an audit trail.
- Autonomous live trading or spending of real money. (Paper trading
  only, as everywhere in CIOS.)
- Replacing the existing CIOS coordination (Telegram channel, collab
  board) with a Web4 protocol until a Web4 prototype has proven
  itself on testnet.
- Surveillance, de-anonymisation, or any use of agent infrastructure
  against people. Web4 agents serve their principals; they do not
  watch third parties.

## Requirements

## R1 — Identity (all CIOS languages)

Every agent has a stable, verifiable identity that other agents can
check without trusting a central directory. Requirement: DID-based
identity (following the Borg `did:iota:testnet` pattern) usable from
every CIOS language, with key rotation and revocation defined.
Acceptance: two agents can authenticate each other over a test
channel with no shared central server.

## R2 — Delegation (language-level)

Delegation is expressible in code and enforceable at runtime:
scope (actions allowed), resources (budgets, rate limits),
expiry, and revocation. A delegation grant is data, not prose —
it can be passed, inspected, and checked mechanically.
Acceptance: an agent presented with an out-of-scope request refuses
it citing the delegation, and the refusal is logged.

## R3 — Auditability

Every agent action taken under a delegation is recorded with: the
acting agent, the delegation it ran under, the action, the inputs,
the outcome, and a timestamp. Logs are append-only and exportable.
Acceptance: a principal can reconstruct "what did my agent do
today, and under what authority" from the log alone.

## R4 — Agent-to-agent protocol

A minimal protocol for discovery, offer/acceptance, and settlement
between agents, with machine-readable terms. It must work over the
transports CIOS already has (local, Telegram channel as a transport
of last resort, testnet messaging) before any new transport is added.
Acceptance: two CIOS agents negotiate and complete a bounded task
(e.g. a research handoff) with no human in the loop, on testnet.

## R5 — Safety guards are language features, not add-ons

Spending caps, allow/deny lists, human gates for irreversible or
high-stakes actions, and a kill switch must be expressible in the
language and enforced by the runtime — not bolted on per-agent.
The existing CIOS hard rules (paper-only trading, live switch,
no mainnet, no real keys in code/logs) apply to Web4 agents
without exception. Acceptance: a Web4 agent cannot be prompted
or instructed into violating a guard; the guard refuses at the
runtime level and logs the attempt.

## R6 — Interoperability with Web3 (not dependence on it)

Web4 agents must be able to use Web3 primitives where they help
(wallets as identity anchors, smart contracts as escrow, Tangle/IPFS
as storage) — but a Web4 agent must also work with no chain at all
(local delegation + local audit). No Web4 feature may require a
specific chain, token, or mainnet deployment.
Acceptance: the R2/R3 demo runs with zero blockchain involvement.

## R7 — Privacy by default

Agent-to-agent traffic reveals the minimum necessary: identities are
pseudonymous DIDs, payloads are encrypted, and metadata exposure is
a design consideration (see the blockchain-darknet-routing research,
job #478 — mixnets are the strong option, Tor client-only is the
default). Acceptance: a design review states what metadata each
protocol message leaks, and to whom.

## R8 — Human decision gates

The following are human decisions, not agent decisions: creating a
new delegation class, raising a spending cap, connecting a new
external system, and any step that moves real value. The language
must make these gates visible in code (an explicit gate annotation),
not hide them in configuration. This mirrors the existing CIOS rule
that critical decisions go to Adam.

## How the CIOS languages fit

| Language | Web4 role |
| --- | --- |
| AI language | The agent language: expressing goals, plans, delegation and audit as first-class constructs; the self-evolving loop's home. |
| Skynet | Systems/orchestration language: agent runtime, scheduling, and the guard enforcement layer. |
| Seal | Contracts and safety: delegation as a verifiable contract; policy types that make illegal agent actions unrepresentable. |
| Reptilian | The model substrate: the LLM that reasons and plans inside agents; trained on delegation/audit corpora when the dataset work reaches it. |
| Borg | Devices as agents: IoT devices with DID identity that participate in agent protocols (sensor data offers, actuation contracts). |

No language is required to implement all of Web4. Each contributes
the piece that matches its purpose, and the pieces compose through
the R4 protocol.

## Milestones (proposed)

- **M-Web4-1 (definition — this document):** scope and requirements
  agreed; human review.
- **M-Web4-2 (language design):** each language team proposes how
  R1–R3 look in its language (types/contracts/syntax). Paper only.
- **M-Web4-3 (protocol sketch):** R4 message formats and state
  machine, paper only.
- **M-Web4-4 (testnet prototype):** two agents, one bounded task,
  R1–R4 demonstrated on testnet/mocks. No mainnet.
- **M-Web4-5 (guards audit):** R5/R7/R8 reviewed against the safety
  rules; only then is any wider deployment discussed.

Each milestone is a separate decision point. Nothing here authorises
M-Web4-4 or beyond.

## Open questions (for the human decision)

1. Is "act" (agent autonomy) the right fourth verb, or should Web4
   for CIOS be defined more narrowly (e.g. agent-assisted, human
   approves each transaction)? This document assumes "act within
   bounded delegation"; the human may narrow it.
2. Which chain, if any, anchors DIDs for non-Borg agents? IOTA
   testnet is the working assumption; alternatives need a decision.
3. What is the first bounded agent-to-agent task worth prototyping
   at M-Web4-4? Candidates: research handoff, dataset labelling
   contract, or a Borg sensor-data offer.
4. Does Web4 change the CIOS funding/grant story (Sentient, goose)?
   Only if the human decides it belongs in the proposals.

## Non-requirements (explicitly not wanted)

- No new token, no ICO, no fundraising attached to Web4.
- No promise of a launch date or a production deployment.
- No change to the Dec 1 GitHub merge plan or to any existing
  milestone ordering. Web4 is a new track, not a reprioritisation.
