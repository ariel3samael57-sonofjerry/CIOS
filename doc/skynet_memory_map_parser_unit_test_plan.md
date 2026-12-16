## Unit Test Plan for Skynet Memory Map Parser

Plan covers parser init, map load, entry decode, bounds check, and cleanup.
Use 8 test vectors: empty map, single entry, overflow, malformed header, cross-arch endian, max size, zero base, and error path.
Each test asserts return code, parsed count, and no leaks via host gate.
Run under CI with t3.micro guard. Fail fast on first mismatch.
Total words kept under limit. All cases paper-only. No secrets or live paths.
