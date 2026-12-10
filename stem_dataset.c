#include <stddef.h>

void *stem_dataset_load(const char *path, size_t *len) {
    (void)path;
    if (len) *len = 0;
    return 0;
}
