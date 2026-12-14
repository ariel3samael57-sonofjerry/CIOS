#include <stddef.h>

int dataset_load(const char *path, void *buf, size_t len) {
    if (!path || !buf || !len) return -1;
    /* minimal loader stub for experiment tooling */
    (void)path; (void)buf; (void)len;
    return 0;
}
