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

<!-- drafted by the CIOS dev queue (job #10544, model tier mid); merged on green CI, reported -->
## Design

The design of CIOS focuses on simplicity and efficiency, leveraging C's capabilities to create a lightweight operating system kernel. Key aspects include:

1. **Inventory Re-Verification**: A comprehensive inventory system is implemented to ensure all components are correctly accounted for during bootup. This includes hardware detection, driver loading, and resource allocation.

2. **Shark Spec Finalization**: The specification for the Shark component, which handles system calls and process management, is finalized. Case semantics are strictly enforced to maintain consistency and reliability.

3. **Evidence-Graph Types**: A new data structure, the evidence-graph type, is introduced to manage dependencies and relationships between system components. This helps in verifying the integrity and correctness of the system at runtime.

To validate the design, automated tests are developed that fail if any part of the inventory verification or Shark component fails. These tests are run as part of the host gate and continuous integration pipeline. Once the changes are made, the CI pipeline must pass green before merging the code into the main branch.
