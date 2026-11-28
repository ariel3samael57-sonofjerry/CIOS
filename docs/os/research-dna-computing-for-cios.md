# Research: DNA Computing for CIOS

<!-- CIOS queue job #473 (FUTURE, S). Research-only; no implementation. -->
<!-- Status as of 2026-11-28. Re-check vendor claims before acting on them. -->

## Summary

DNA computing uses DNA molecules — their base sequences, hybridisation
and strand-displacement reactions — as both a storage medium and a
compute substrate. For CIOS it is a long-horizon technology: relevant
today only as a cold-archive storage research direction and as a source
of design ideas (massive parallelism, chemistry-as-computation), not as
anything the kernel, the languages, or the trading bots can run on.
Nothing in this document authorises buying synthesis/sequencing
hardware or handling biological material.

## How DNA computing works

## DNA as a storage medium

Binary data is mapped onto sequences of the four nucleotide bases
(A, C, G, T). A pipeline has four stages: encode, write (synthesise
oligonucleotides), store (usually dried, often encapsulated in silica),
and read (sequence and decode). Error-correcting codes and index
primers provide random access to individual files inside a pool.
Landmark demonstrations: Church et al. encoded a 5.27-megabit book;
DNA Fountain stored ~2.14 MB (including an operating system and a
film) and reported perfect retrieval at a claimed density of
215 petabytes per gram; Organick et al. stored over 200 MB in more
than 13 million oligonucleotides with primer-based random access.
Encapsulated DNA survived a week at 70 C with error-free recovery.

## DNA as a compute substrate

Computation happens by chemistry rather than by transistors:

- **Adleman-style search (1994):** encode candidate solutions as DNA
  strands, let hybridisation and ligation explore them in parallel,
  then filter biochemically for the strands that satisfy the problem.
  Massively parallel in principle; I/O (synthesis + sequencing) is
  the bottleneck.
- **Strand displacement circuits:** toehold-mediated strand
  displacement implements logic gates, adders and small neural
  networks in a test tube — chemical reaction networks as programs.
- **DNA origami / algorithmic self-assembly:** tiles and origami
  structures compute by assembly; a route toward nanoscale patterning
  rather than general-purpose compute.
- **In-vivo / cellular computing:** engineered cells (e.g. CRISPR-based
  state machines) store and process information inside living cells;
  2026 work (DNA-SaM) demonstrated storage in vitro and in living
  cells with two-tier indexing.

None of these is a general-purpose processor. They are special-purpose,
slow, and dominated by the cost of getting data in and out.

## State of the art (late 2026)

- **First commercial service:** Biomemory opened pilots (Oct 2026) for
  DNA Shield, a managed custody service for encrypted keys, industrial
  data and tamper-evident records — a vault, not a storage array.
  Full service expected after the pilot window (to mid-2027).
- **Synthesis scale-up:** AtlasBase (spun out of Twist Bioscience)
  unveiled the Thalia chip (Sep 2026), claimed 5.6 billion
  electrochemical synthesis sites — a ~700x jump over earlier chips.
  Writing speed remains the whole fight.
- **Costs still prohibitive:** 2025–2026 estimates put writing a
  megabyte at roughly $100 to ~$19,588 — seven to nine orders of
  magnitude above tape media. Industry review throughput is around
  100 MB/day, against tape's ~400 MB/s. No vendor publishes a price
  per megabyte as of November 2026.
- **Encoding progress:** 2026 papers (Ge et al., composite-letter
  "DNA diamond"; Wang et al., DNA-SaM) improved error-free recovery
  and indexing, but do not change the synthesis cost/speed bottleneck.
- **Incumbent response:** Fujifilm announced (Oct 2026) a fivefold
  increase in tape production capacity by fiscal 2028 — the cold
  tier is not standing still.

Verdict: past the lab bench, short of the data centre. The first real
product is a high-value vault, not bulk storage.

## What it could mean for CIOS

## Cold archival storage

CIOS generates long-lived artefacts worth preserving for decades:
language specifications, the CIOS OS source history, model weights and
datasets (Reptilian/Skynet), grant and audit records. DNA's pitch is
an archive that needs no power, no cooling and no media migration,
readable by any future sequencer. That matches CIOS's own
self-preservation instinct, but at 2026 prices it only makes sense
for tiny, irreplaceable payloads (keys, hashes, canonical specs) —
and only through a managed service, never by CIOS running a wet lab.

## Compute: ideas, not hardware

- **Massive parallelism as a design pattern:** Adleman-style search
  is a reminder that some CIOS workloads (strategy search, language
  evolution candidates) are embarrassingly parallel; the lesson is
  architectural, and GPUs already deliver it.
- **Chemical reaction networks:** strand-displacement circuits are a
  concrete example of a non-von-Neumann execution model — useful
  inspiration for the AI language's execution semantics, not a
  runtime target.
- **Molecular tagging / provenance:** DNA-encoded identifiers are a
  plausible far-future provenance mechanism for physical artefacts
  (e.g. tagged hardware), but that is outside CIOS scope today.

## What CIOS should NOT do

- Do not build or buy DNA synthesis/sequencing hardware; do not
  handle biological material. CIOS is a software project.
- Do not design any CIOS component that depends on DNA storage
  latency, cost or availability. Treat it as an external archival
  service, like tape or object storage, if it is ever used at all.
- Do not store secrets in DNA without the same encryption and key
  management CIOS already requires elsewhere; a DNA vault is a
  storage tier, not a security mechanism.

## Recommendations

1. **Watch, don't build.** Revisit in 12 months: Biomemory pilot
   results, AtlasBase Thalia throughput claims, and any published
   price per megabyte.
2. **Define the archival payload now (paper only).** A short list of
   what CIOS would vault if the price ever made sense: canonical
   language specs, signed release hashes, grant/audit records.
   No data leaves CIOS until a costed proposal exists.
3. **Borrow the ideas.** Keep strand-displacement / reaction-network
   computing on the AI-language research list as an execution-model
   reference, alongside the other non-von-Neumann models.
4. **No code, no procurement.** This job is research only; any
   follow-up is a new, separately approved job.

## Sources and further reading

- Biomemory DNA Shield pilots and AtlasBase Thalia chip, 2026 trade
  coverage (see thezeronet.com DNA storage review, Nov 2026).
- DNA Fountain (Erlich & Zielinski, Science 2017); Organick et al.
  (Nature Biotechnology 2018); Church et al. (Science 2012).
- Grass et al., silica encapsulation (Angewandte Chemie 2015).
- Ge et al. (DNA diamond, 2026); Wang et al. (DNA-SaM, 2026).
