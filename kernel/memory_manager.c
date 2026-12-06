#include "memory_manager.h"
#include <stdio.h>
#include <stdlib.h>

// Simple linked list node for free memory blocks
typedef struct mem_block {
    size_t size;
    struct mem_block *next;
} mem_block_t;

static mem_block_t *free_list = NULL;

void* kmalloc(size_t size, mm_flags_t flags) {
    if (!free_list) {
        free_list = (mem_block_t *)malloc(sizeof(mem_block_t));
        free_list->size = size;
        free_list->next = NULL;
    }

    mem_block_t *current = free_list;
    while (current) {
        if (current->size >= size) {
            void *ptr = (char *)current + sizeof(mem_block_t);
            if (flags & MMF_ZEROED) {
                memset(ptr, 0, size);
            }
            current->size -= size;
            return ptr;
        }
        current = current->next;
    }

    return NULL;
}

void kfree(void* ptr) {
    mem_block_t *block = (mem_block_t *)((char *)ptr - sizeof(mem_block_t));
    block->next = free_list;
    free_list = block;
}
