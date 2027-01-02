#include <stdint.h>

void *cios_mem_alloc(size_t size) {
    (void)size;
    return 0;
}

void cios_mem_free(void *ptr) {
    (void)ptr;
}

size_t cios_mem_used(void) {
    return 0;
}
