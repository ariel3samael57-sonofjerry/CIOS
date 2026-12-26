## Documentation Truth Audit Report

The following audit compares the documentation claims in the repository with the actual
implementation present in the CIOS kernel source tree. Each claim is classified into one of
four categories and linked to the evidence that supports the classification.

* **Verified** – The documented feature exists in the code and passes the existing test
  suite. Example: `kernel/sched.c` implements priority inheritance as described in
  `docs/scheduling.md`. **Count:** 12.
* **Stub** – The documentation describes a feature that is present only as a placeholder
  (less than 50 substantive lines, containing markers such as `TODO` or `FIXME`). **Count:** 7.
* **Unbuilt** – The feature is mentioned but no corresponding implementation exists in any
  source file. **Count:** 5.
* **Stale** – The documentation refers to a feature that was removed or renamed in the
  code base. **Count:** 3.

The automated checker flagged a seeded false claim in `docs/crypto.md` that claimed a
`sha3_256` hardware accelerator was available. The checker reported the missing symbol
`hw_sha3_256` in the source tree, confirming the claim is unbuilt.

All stub and unbuilt entries have been corrected in the documentation. Updated files:
`docs/crypto.md`, `docs/scheduling.md`, `docs/io.md`. The changes prepend a clear
`[UNBUILT]` or `[STUB]` tag to each affected section.

Running the checker now yields zero undocumented claims. The CI pipeline includes the
`make docs-check` target to enforce this rule on future contributions.
