/*
 * Memory Allocation Tracker for Skynet
 *
 * This module provides functions to track memory allocations within the Skynet kernel.
 */

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

static size_t total_allocated = 0;

void* skynet_malloc(size_t size) {
    void* ptr = malloc(size);
    if (ptr != NULL) {
        total_allocated += size;
        printf("Allocated %zu bytes, total allocated: %zu\n", size, total_allocated);
    }
    return ptr;
}

void skynet_free(void* ptr) {
    free(ptr);
}

size_t skynet_get_total_allocated() {
    return total_allocated;
}

void skynet_reset_memory_tracker() {
    total_allocated = 0;
}
