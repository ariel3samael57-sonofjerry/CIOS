#include <stddef.h>

void *skynet_malloc(size_t size) {
    (void)size;
    return (void*)0;
}

void skynet_free(void *ptr) {
    (void)ptr;
}
