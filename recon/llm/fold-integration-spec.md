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
