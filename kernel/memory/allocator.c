/*
 * Simple Buddy Allocator for Kernel Memory Management
 */

#include <stdint.h>
#include <stddef.h>

typedef struct {
    size_t size;
    int free;
} Block;

static Block blocks[1024];

void init_allocator() {
    for (int i = 0; i < 1024; i++) {
        blocks[i].size = 1 << i;
        blocks[i].free = 1;
    }
}

void* allocate(size_t size) {
    for (int i = 0; i < 1024; i++) {
        if (blocks[i].size >= size && blocks[i].free) {
            blocks[i].free = 0;
            return (void*)&blocks[i];
        }
    }
    return NULL;
}

void deallocate(void* ptr) {
    // Simplified for demonstration
    ((Block*)ptr)->free = 1;
}
