/*
 * Simple heap allocator for Skynet bytecode interpreter
 */

#include <stdint.h>
#include <stddef.h>

typedef struct {
    size_t size;
    int free;
} block_header;

static void* heap_start = NULL;
static size_t heap_size = 0;

void init_heap(size_t initial_size) {
    heap_start = malloc(initial_size);
    if (!heap_start) return;
    heap_size = initial_size;
    ((block_header*)heap_start)->size = initial_size - sizeof(block_header);
    ((block_header*)heap_start)->free = 1;
}

void* allocate(size_t size) {
    block_header* current = (block_header*)heap_start;
    while (current && !(current->free && current->size >= size)) {
        current = (block_header*)((char*)current + sizeof(block_header) + current->size);
    }
    if (!current) return NULL;
    current->free = 0;
    return (char*)current + sizeof(block_header);
}

void deallocate(void* ptr) {
    block_header* header = (block_header*)((char*)ptr - sizeof(block_header));
    header->free = 1;
}
