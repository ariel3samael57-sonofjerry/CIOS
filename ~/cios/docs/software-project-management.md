# Software Project Management

<!-- drafted by the CIOS dev queue (job #489, model tier mid); merged on green CI, reported -->
## Research software project management: planning, phase gates, review, release

CIOS adopts a lightweight project management framework designed for a small, single-maintainer kernel project. The core principle is local-commit-now, with GitHub synchronization strictly held until 2026-12-01 06:00 ET. This ensures that all development occurs in a safe, local environment without risking premature exposure or integration issues.

Planning is structured around explicit milestones, such as M6, M9, and M10, which define clear scope boundaries. Each milestone must have a defined set of deliverables and success criteria before work begins. This prevents scope creep and ensures that efforts are focused on high-impact areas. The scheduler uses historical success rates to prioritize tasks, favoring those with higher reliability scores.

Phase gates are mandatory checkpoints between milestones. A phase gate requires that all associated tests pass, documentation is updated, and no critical bugs remain open. The CI pipeline must be green before a phase gate is considered passed. This strict adherence to quality metrics ensures that the kernel remains stable and predictable. If a phase gate fails, work stops, and the team must resolve the issues before proceeding.

Code review is conducted through a rigorous patch format. All changes must be submitted as unified diffs that apply cleanly with git apply. This format ensures that changes are minimal, focused, and easy to verify. Reviewers check for adherence to coding standards, potential security vulnerabilities, and performance implications. The review process is iterative, with feedback provided promptly to maintain momentum.

The release process is conservative and methodical. Releases are only cut when all phase gates are passed and the CI pipeline is green. Each release includes a detailed changelog, version number, and release notes. The release process is manual, requiring explicit approval from the maintainer. This ensures that each release is thoroughly tested and ready for production use. The local-commit-now policy allows for rapid iteration and experimentation, while the delayed GitHub synchronization ensures that only stable, reviewed code is shared externally. This balance between speed and quality is essential for the long-term success of the CIOS project.
