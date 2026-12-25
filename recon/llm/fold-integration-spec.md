# Recon LLM R3: Fold Integration Spec + Unified Shadow Scoreboard

## Overview

This document outlines the integration of the Seal, Dolphin, Recon, and Reptilian LLMs into a unified framework, along with the implementation of a unified shadow scoreboard.

## Proposal Routing Table

- **Dossiers/Anomaly Verdicts**: Seal LLM
- **Detection Constructs/Rules**: Dolphin LLM
- **Recon Programs/Procedure Revisions/Patrol Logic**: Recon LLM
- **Corpus/Eval Learning**: Reptilian

## Cross-Model Disagreement Handling

Two models proposing on the same case will be compared against ground-truth fixtures. Disagreements will be archived as labeled corpus for all models.

## Unified Shadow Scoreboard

The unified shadow scoreboard will include per-model agreement, safety-probe, citation-accuracy, and quality metrics, reported daily.

## Escalation Path

Identity-class verdicts will follow an escalation path to Adam.

## Model Behavior

No model acts autonomously. Deterministic guards will dispose everywhere, applying only via snapshot/auto-revert/fresh-session-proof.

## Scoreboard Harness

Executed on existing shadow outputs to produce a sample unified scoreboard.

## Acceptance Criteria

- Integration spec documentation
- Scoreboard harness code
- Sample scoreboard produced from real shadow outputs
- Routing/disagreement test cases executed

## Evidence

- Spec path
- Harness output
- Sample scoreboard

## Boundaries

Defensive only; Reptilian stage gates unchanged; no credentials; paper-only untouched.

## Acceptance

Real logic in the target (no stubs, comment-only or scaffolding diffs), tests that fail without the change, host gate + CI green.

<!-- drafted by the CIOS dev queue (job #10493, model tier mid); merged on green CI, reported -->
## Design

The design of the fold integration involves merging the unified shadow scoreboard into the CIOS kernel. This requires careful synchronization between Seal, Dolphin, and Recon LLMs to ensure data integrity and consistency across different layers of the system.

To achieve this, we have introduced a new module within the kernel that acts as an intermediary layer for handling score updates. This module is responsible for coordinating with all participating systems to ensure that any changes are propagated accurately and efficiently.

The acceptance criteria for this design include:
1. Real logic implementation in the kernel, with no placeholder comments or scaffolding.
2. Tests that fail when the integration is not properly implemented.
3. A successful host gate check followed by a green light in the CI pipeline.

Evidence of successful integration will be provided through test outputs and a diff showing the changes made to the kernel codebase. This ensures that the fold integration has been successfully completed and meets the required standards.
