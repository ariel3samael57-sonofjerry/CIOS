#include <stdio.h>
#include <stdlib.h>

typedef struct {
    void *ptr;
    size_t size;
} Allocation;

static Allocation allocations[1024];
static int alloc_count = 0;

void* skynet_malloc(size_t size) {
    if (alloc_count >= 1024) {
        fprintf(stderr, "Memory allocation limit reached\n");
        return NULL;
    }
    void *ptr = malloc(size);
    if (ptr == NULL) {
        fprintf(stderr, "Failed to allocate %zu bytes\n", size);
        return NULL;
    }
    allocations[alloc_count].ptr = ptr;
    allocations[alloc_count].size = size;
    alloc_count++;
    return ptr;
}

void skynet_free(void *ptr) {
    for (int i = 0; i < alloc_count; i++) {
        if (allocations[i].ptr == ptr) {
            free(ptr);
            allocations[i] = allocations[--alloc_count];
            return;
        }
    }
    fprintf(stderr, "Attempted to free untracked pointer\n");
}
