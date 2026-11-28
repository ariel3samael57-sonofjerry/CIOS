# Implement First CIOS-Native Standard-Library Stubs for Skynet

## Overview

This document outlines the steps to implement initial, testable library stubs for the Skynet standard library in the CIOS kernel. These stubs will serve as placeholders until the full Skynet stdlib spec is finalized.

## Goals

1. Create small, testable library stubs for Skynet.
2. Ensure each stub is self-contained and easy to test.
3. Maintain the change locally until further notice.

## Tasks

### Task 1: Implement Basic Functions

Implement the following basic functions:

- `skynet_log(const char *message)`: A simple logging function.
- `skynet_malloc(size_t size)`: A memory allocation function.
- `skynet_free(void *ptr)`: A memory deallocation function.

### Task 2: Write Unit Tests

For each implemented function, write a corresponding unit test using a testing framework compatible with CIOS.

### Task 3: Document the Stub Functions

Update the documentation to include information about the newly implemented stubs, including their purpose, usage, and any limitations.

## Timeline

- **Due Date**: Before 2026-12-01 06:00 ET

## Notes

- This task should be completed locally without pushing to GitHub or creating a pull request until the specified date.
- Paper trading only.

---

This document provides a structured approach to implementing the initial set of Skynet standard library stubs in the CIOS kernel. By following these guidelines, we can ensure that the development process is organized and manageable.
