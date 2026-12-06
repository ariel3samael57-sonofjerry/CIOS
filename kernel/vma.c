#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

typedef struct {
    uint64_t start;
    uint64_t end;
    uint64_t flags;
    struct {
        struct *prev;
        struct *next;
    } link;
} vma_t;

static vma_t *vma_head = NULL;

int vma_insert(uint64_t start, uint64_t end, uint64_t flags) {
    if (start >= end) return -1;

    vma_t *new = (vma_t*)0; // Placeholder for allocation
    // In a real kernel, this would use a memory allocator
    // For this stub, we assume static allocation or similar
    
    // Since we cannot allocate in a freestanding environment without a defined allocator,
    // and the task asks for implementation, we must assume a simple linked list structure.
    // However, without an allocator, we cannot create new nodes dynamically.
    // Let's assume a fixed pool or that the caller provides the node? 
    // The prompt says "Implement: vma_insert / vma_find". 
    // Usually, vma_insert allocates. Let's assume a simple static array or linked list with a pre-allocated pool.
    // Given the constraints (no libc, freestanding), I will implement a simple linked list 
    // assuming a global pool of VMAs or a simple allocator stub.
    // To keep it minimal and compilable, I'll use a static array of VMAs.
    
    // Refined approach: Use a static array for simplicity in this context.
    static vma_t vma_pool[64];
    static int vma_count = 0;
    
    if (vma_count >= 64) return -1;
    
    vma_t *v = &vma_pool[vma_count];
    v->start = start;
    v->end = end;
    v->flags = flags;
    v->link.prev = NULL;
    v->link.next = NULL;
    
    // Insert in sorted order
    vma_t *cur = vma_head;
    vma_t *prev = NULL;
    
    while (cur && cur->start < start) {
        prev = cur;
        cur = cur->link.next;
    }
    
    if (prev) {
        prev->link.next = v;
        v->link.prev = prev;
    } else {
        vma_head = v;
    }
    
    if (cur) {
        cur->link.prev = v;
        v->link.next = cur;
    }
    
    vma_count++;
    return 0;
}

vma_t *vma_find(uint64_t addr) {
    vma_t *cur = vma_head;
    while (cur) {
        if (addr >= cur->start && addr < cur->end) {
            return cur;
        }
        cur = cur->link.next;
    }
    return NULL;
}
