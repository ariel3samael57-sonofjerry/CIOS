/*
 * Basic memory allocation stub for Skynet
 */

#include <stddef.h>

void* skynet_malloc(size_t size) {
    return malloc(size);
}

void skynet_free(void* ptr) {
    free(ptr);
}

void* skynet_realloc(void* ptr, size_t size) {
    return realloc(ptr, size);
}

size_t skynet_mallopt(int param, int value) {
    // Placeholder for future implementation
    return 0;
}

int skynet_memalign(size_t alignment, size_t size) {
    // Placeholder for future implementation
    return 0;
}
