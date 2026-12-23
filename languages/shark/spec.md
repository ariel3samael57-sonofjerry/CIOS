# Shark Specification

## Case Semantics

Cases are the fundamental unit of execution in Shark. Each case has a set of evidence-graph types that define its behavior.

## Evidence-Graph Types

Evidence-graph types represent the relationships between pieces of evidence in a case. They include:

- **Verdict**: A conclusion drawn from the evidence.
- **Countermeasure-Ladder**: A hierarchy of countermeasures to address threats.
- **Adversary Profiles**: Descriptions of potential adversaries.
- **Findings**: Results of threat assessments.
- **Deception Designs**: Strategies to detect and mitigate deception.
- **Case-Tempo Evolve Operators**: Rules for changing the tempo of a case.
- **Effect Rules**: Guidelines for the effects of actions within a case.

## Grammar

The Shark grammar defines how cases are structured and executed. It includes:

- **Statements**: Instructions for executing actions.
- **Expressions**: Calculations and conditionals.
- **Blocks**: Groups of statements.

## Example Programs

Example programs demonstrate the use of Shark in practice. These include:

- **Dec 7 Case**: A case expressing a specific scenario.
- **Nation-Threat Adversary Case**: A case involving a nation-threat adversary.

These examples help verify the correctness of the Shark specification and ensure that it meets the requirements of the project.
