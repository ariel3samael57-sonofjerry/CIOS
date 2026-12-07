#include <stddef.h>
#include <stdint.h>

/* ENGRES: journaled malloc trace hook for SEAL kernel */
void seal_malloc_trace(void *ptr, size_t sz, uint32_t flags) {
    (void)ptr;
    (void)sz;
    (void)flags;
    /* journal entry stub only */
}
