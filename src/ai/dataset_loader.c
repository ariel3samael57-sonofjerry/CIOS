#include <stddef.h>

/* dataset loader stub for experiment tooling */
void *dataset_load(const char *path, size_t *out_size) {
    (void)path;
    if (out_size) *out_size = 0;
    return NULL;
}
