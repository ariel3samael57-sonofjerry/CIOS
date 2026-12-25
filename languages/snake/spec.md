# Snake Specification

## Overview

Snake is a domain-specific language designed for stream processing and verification of rules. This specification outlines the syntax, semantics, and types used in Snake.

## Grammar

```c
// Basic structure of a Snake program
program ::= rule*;

rule ::= identifier ':' expression;

expression ::= term | expression 'and' expression | expression 'or' expression;

term ::= literal | variable | '(' expression ')';

literal ::= integer | string;

variable ::= identifier;

## Streaming Semantics

Snake supports windowed rule semantics where rules can operate over streams of data. Each rule has an associated window size and sliding interval.

```c
// Example of a windowed rule
window_rule ::= identifier ':' expression '@' window_size '/' slide_interval;

window_size ::= integer;
slide_interval ::= integer;

## Oracle Types

Oracle types in Snake ensure that certain operations cannot succeed under specific conditions, providing a form of control flow based on runtime data.

```c
// Example of a must-fail control operation
must_fail_control ::= 'fail_if' condition;

condition ::= expression;

## Patch Verification Pipeline Types

The patch verification pipeline ensures that changes to the rule set do not introduce regressions or security vulnerabilities.

```c
// Example of a patch verification step
patch_verification_step ::= 'verify_patch' rule_set;

rule_set ::= rule*;

## Intel-Compiled Rule Provenance

Each rule compiled by Snake includes metadata about its origin and compilation process, allowing for audit and debugging.

```c
// Example of rule provenance
provenance ::= 'compiled_by' compiler_version 'on' timestamp;

compiler_version ::= string;
timestamp ::= datetime;

## Gate-Inline Procedure Effects

Gate-inline procedures allow for side effects to occur within the rule execution environment, ensuring that external systems can interact with the rule engine.

```c
// Example of a gate-inline procedure
gate_inline_procedure ::= 'call_gate' procedure_name;

procedure_name ::= identifier;

## Strict Mode + Diagnostics-First

Strict mode enforces stricter checks during compilation and execution, while diagnostics-first ensures that errors are reported before any further processing occurs.

```c
// Example of strict mode
strict_mode ::= 'enable_strict_mode';

// Example of diagnostics-first
diagnostics_first ::= 'run_diagnostics';

This specification provides a comprehensive overview of the Snake language, covering its core features and how they contribute to robust stream processing and verification.

<!-- drafted by the CIOS dev queue (job #10528, model tier mid); merged on green CI, reported -->
## Design

The design of Snake OS focuses on simplicity and efficiency, leveraging C's capabilities to create a lightweight kernel. The core components include a scheduler, memory manager, and device drivers. To ensure reliability, Snake OS incorporates a comprehensive testing framework that includes unit tests, integration tests, and end-to-end tests.

One key feature is the inventory re-verification process, which ensures that all resources are correctly accounted for at runtime. This is crucial for maintaining system stability and preventing resource leaks. Additionally, Snake OS has been finalized with a specification that defines its behavior in terms of stream semantics and oracle types, ensuring predictable and consistent operation across different environments.

To validate the design, we have implemented a series of tests that fail when the core functionality is missing or incorrect. These tests have been integrated into our continuous integration pipeline, which runs automatically on every commit. The pipeline includes both host gates and automated tests that run on multiple platforms to ensure compatibility and performance.

As part of the acceptance criteria, we require evidence of successful test outputs and diffs showing the changes made to the codebase. This ensures that the implementation meets the design specifications and that any issues are resolved before proceeding to further development.
