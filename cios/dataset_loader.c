#include <stddef.h>

void *cios_load_dataset(const char *path, size_t *out_size) {
    (void)path;
    if (out_size) *out_size = 0;
    return NULL;
}
