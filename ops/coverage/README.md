# Coverage Map and Gate

## Overview

This document outlines the process for generating a coverage map and implementing a coverage gate for the CIOS kernel. The goal is to ensure that all executable tests cover at least 50% of substantive lines and that there is no regression in coverage when new or changed code is introduced.

## Steps

1. **Generate Coverage Map**: Use a tool like `gcov` or `lcov` to generate a coverage map for each module. This map should include information about executable tests, assertions, and the last run status.

2. **Coverage Gate**: Implement a coverage gate to measure the baseline coverage and ensure that any changes made do not regress the coverage. The gate should block any PRs that introduce uncovered critical modules.

3. **Diagnostics-First**: Before submitting a PR, perform diagnostics to identify and fix correctable errors in place. Ensure that the logic is real and that tests fail without change.

4. **Anti-Stub**: Ensure that the logic contains at least 50 substantive lines and that there are no placeholder/stub/pseudocode markers. Tests should fail without change initially.

5. **Merge != Landed**: Merge the PR into a staging branch and perform a live-path proof with numbers in the PR. Only merge the PR if the host gate and CI are green.

6. **Hard Guards Untouched**: Do not spend time on hard guards; they should remain untouched.

## Acceptance Criteria

- Real logic in the target.
- Tests fail without change.
- Host gate + CI green.
- Live-proof numbers.

---

This README provides a high-level overview of the coverage map and gate process. Detailed instructions will be provided in subsequent documents.
