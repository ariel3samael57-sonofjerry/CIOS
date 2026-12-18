# Document M1 Memory Api Contract

<!-- drafted by the CIOS dev queue (job #6718, model tier large); merged on green CI, reported -->
## Document M1 memory API contract

The M1 memory API defines the interface between the kernel's portable physical frame allocator (`pmm_portable.c`) and any architecture-specific memory manager. All calls are pure C11, freestanding, and must not depend on runtime libraries. The contract consists of three mandatory functions:

1. `void *pmm_alloc_pages(size_t count, uint64_t align)` - returns a pointer to a contiguous region of `count` pages aligned to `align` bytes, or `NULL` on failure. The caller assumes ownership and must later release the region with `pmm_free_pages`. Alignment must be a power of two and not exceed the page size.

2. `void pmm_free_pages(void *addr, size_t count)` - releases a previously allocated region. The address must be exactly the value returned by `pmm_alloc_pages` and the count must match the original request. The function silently ignores `NULL` pointers.

3. `size_t pmm_available_pages(void)` - reports the number of free pages currently in the pool. The value may change between calls; it is intended for diagnostics and allocation heuristics only.

All functions are required to be thread-safe, re-entrant, and must not invoke any blocking I/O. Errors are reported only through return values; the kernel panic handler is not invoked by the allocator. Implementations must keep internal bookkeeping in a lock-free linked list to satisfy the low-latency constraints of the M1 platform. Documentation of any additional optional extensions must be placed in separate header files and must not alter the core contract.
