/*
 * Skynet Memory Arena Allocator Stub
 *
 * This is a placeholder implementation of a memory arena allocator for use in
 * the CIOS kernel. It provides basic functionality to allocate and free memory
 * blocks within a fixed-size arena.
 */

#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint8_t *arena;
    size_t size;
    size_t used;
} skynet_memory_arena;

void skynet_memory_init(skynet_memory_arena *arena, void *buffer, size_t size) {
    arena->arena = buffer;
    arena->size = size;
    arena->used = 0;
}

void *skynet_memory_alloc(skynet_memory_arena *arena, size_t size) {
    if (arena->used + size > arena->size) {
        return NULL; // Out of memory
    }
    void *ptr = arena->arena + arena->used;
    arena->used += size;
    return ptr;
}

void skynet_memory_free(skynet_memory_arena *arena, void *ptr) {
    // No-op for simplicity
}
