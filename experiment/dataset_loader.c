#include <stddef.h>

void *dataset_loader_load(const char *path, size_t *size) {
    (void)path;
    if (size) *size = 0;
    return NULL;
}
