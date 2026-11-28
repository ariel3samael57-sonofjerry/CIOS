# Research: Blockchain Darknet Routing Designs for CIOS

<!-- CIOS queue job #478 (FUTURE, S). Research-only; no implementation. -->
<!-- Status as of 2026-11-28. Defensive/privacy research only. -->
<!-- Bounds: public sources only; Tor is client-only, never a relay; -->
<!-- no illicit use; no other people's private data. -->

## Summary

"Blockchain darknet routing" covers two overlapping ideas: (a) using a
blockchain as the trust/coordination layer for an anonymity network
(node registry, staking, incentives, credentials), and (b) routing
traffic for blockchains themselves anonymously (hiding who submitted
a transaction). The mature reference design is Nym's mixnet; Tor and
I2P are the deployed baselines it is measured against; Katzenpost,
Loopix, HORNET and Nox are the research frontier. For CIOS the
relevant takeaway is narrow: blockchain-backed topology + staking is
the best-known answer to Sybil attacks on open anonymity networks,
and mixnets (not onion routing) are the answer to a global passive
adversary — but both come with latency, complexity and token-economics
costs that make them a future networking option, not a current CIOS
dependency.

## Background: onion routing and its limits

## Tor (low-latency onion routing)

Three relays, layered encryption; no single relay sees both source
and destination. Directory authorities (centralised, trusted) publish
the node list. TCP-only. Vulnerable by design to traffic analysis:
an adversary watching both ends can correlate timing. 2026 saw
emergency Tor Browser releases (15.0.11–13 in May) under active
attack pressure. Tor is client-only for CIOS — never run a relay.

## I2P (garlic routing, DHT directory)

Replaces Tor's central directory with a distributed hash table and
bundles multiple messages per "garlic" clove. Same low-latency
timing vulnerability. 2026: I2P 2.11.0 (Feb) shipped post-quantum
crypto at the ratchet layer by default; 2.12.0 (Apr) improved PQ
interoperability. The Feb 2026 Kimwolf botnet — ~700,000 hostile
nodes in a Sybil attack — was a live stress test of open-membership
anonymity networks and a warning about DHT-based routing (eclipse
and Sybil attacks on the routing table).

## The global passive adversary (GPA)

An adversary that can observe traffic across the whole network (a
state-level observer, or a large ISP/cloud provider) defeats Tor and
I2P by timing correlation alone, without breaking any crypto. The
systems designed against a GPA are packet-mix networks.

## Mixnets: the GPA answer

## Loopix (USENIX Security 2017)

The foundational design: Poisson-distributed random delays at each
mix node, cover (dummy) traffic so observers cannot tell when real
communication happens, per-packet routing instead of long-lived
circuits, and the Sphinx packet format (fixed-size, unlinkable
packets). Latency is seconds to minutes — the price of GPA defence.

## Nym (production since 2022)

Loopix-based, and the clearest example of blockchain in the loop:

- **Blockchain topology:** the Nyx blockchain (Cosmos SDK) is the
  node registry, replacing Tor's directory authorities and I2P's
  DHT. This avoids DHT eclipse/Sybil vectors.
- **Stake-weighted selection:** mixnode operators bond NYM tokens;
  delegators add stake; well-staked, well-performing nodes are
  selected into an active set (~550+ nodes, 64 countries, ~3 billion
  packets/day as of 2026). Staking raises the cost of Sybil attacks.
- **Reputation and rewards:** measured performance feeds a reputation
  score; active-set nodes are rewarded. A 2026 PETS paper showed
  the performance-measurement mechanism is vulnerable to "framing"
  attacks by low-stake nodes — staking is not a solved Sybil defence.
- **Anonymous credentials:** zk-nym zero-knowledge credentials
  decouple payment from usage; NymVPN (mixnet mode vs WireGuard
  "Fast" mode) is the consumer product. 2026 roadmap: post-quantum
  key exchange (Lewes Protocol), pay-as-you-go credentials.
- **IP Packet Router:** routes raw IP (UDP and any IP protocol),
  unlike Tor's TCP-only design.

## Katzenpost (research, post-quantum from day one)

Federated mixnet, Sphinx-based, post-quantum throughout. No
production Python SDK; Go implementation. The reference for a
post-quantum mixnet design, not a deployment target.

## Other research systems

- **HORNET (ACM CCS 2015):** stateless high-speed onion routing at
  the network layer — speed over GPA defence.
- **Nox (2024–2025):** a Sphinx mixnet specifically for anonymous
  blockchain transaction relay — the most concrete performance
  numbers available for Sphinx-based mixnets.
- **Outfox (ACM SIGCOMM 2025):** post-quantum packet format for
  layered mixnets.

## Blockchain's roles in these designs

| Role | Mechanism | Example |
| --- | --- | --- |
| Node registry / topology | On-chain list of nodes, keys, endpoints | Nym (Nyx chain) |
| Sybil resistance | Staking/bonding raises attack cost | Nym mixnodes |
| Incentives | Token rewards for relaying, slashing for misbehaviour | Nym, NYM token |
| Anonymous payment | ZK credentials unlink payment from use | zk-nym |
| Transaction privacy | Mixnet relay hides the origin of a tx | Nox |
| Decentralised directory | Replaces trusted directory authorities | Nym vs Tor |

What the blockchain does NOT do: it does not anonymise traffic by
itself (that is the mixnet's job), and a public ledger can itself
leak metadata if payments or node identities are linkable — hence
the ZK credentials.

## Relevance to CIOS

## Networking / privacy

- **CIOS agent coordination** (Muse ↔ Grok ↔ Ubuntu bot) currently
  runs over the Telegram channel and the collab board. A mixnet
  would be relevant only if CIOS needed metadata-resistant
  coordination — e.g. agents communicating without revealing who
  talks to whom, or when. That is not a current requirement.
- **Research/intel gathering:** CIOS research already uses Tor
  client-only. A mixnet client (Nym) is a stronger option for
  GPA-grade threat models, at the cost of seconds-to-minutes latency.
- **Borg / IoT:** Borg devices phoning home over a mixnet would hide
  device locations and traffic patterns; Nym's raw-IP routing (UDP
  included) fits IoT better than Tor. Still future work.

## What CIOS should NOT do

- Do not run mixnet/Tor exit or relay infrastructure; do not run
  any node that carries other people's traffic.
- Do not launch a token, a chain, or an incentive scheme for routing.
  CIOS has no token and no plan for one; Nym's tokenomics are a
  case study, not a template to copy.
- Do not use anonymity tooling for illicit purposes, to evade lawful
  process, or to access other people's private data. The bounds in
  the project record apply: public sources only, Tor client-only.
- Do not build CIOS features that depend on mixnet latency or
  availability. Treat anonymous transport as an optional client-side
  layer, like Tor today.

## Recommendations

1. **Keep Tor client-only** as the CIOS anonymous-transport default;
   document the Nym mixnet as the upgrade path if a GPA-grade threat
   model ever applies.
2. **Watch Nym's 2026–2027 roadmap** (PQ key exchange, pay-as-you-go
   credentials) and the PETS-2026 framing-attack follow-ups — the
   reputation/Sybil story is not settled.
3. **If Borg ever needs anonymous device transport**, prototype with
   a Nym client (websocket API / local daemon) behind an interface,
   so the transport is swappable; do not bake any one network in.
4. **No chain, no token.** Any CIOS networking design must work
   without CIOS issuing or holding tokens.
5. **No code in this job.** Research only; any prototype is a new,
   separately approved job.

## Sources

- Nym documentation, "Nym vs VPNs, Tor, I2P, and E2EE" (Jul 2026).
- "Defending Against a Global Passive Adversary" (ungovernable.tech,
  2026): Tor/I2P status, Kimwolf Sybil attack, Nym/Katzenpost.
- "Analysis and Attacks on the Reputation System of Nym",
  Proceedings on Privacy Enhancing Technologies 2026(2).
- Loopix (Piotrowska et al., USENIX Security 2017); Nox (2024–2025);
  Outfox (ACM SIGCOMM 2025).
