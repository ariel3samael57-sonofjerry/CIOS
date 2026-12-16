#include <stddef.h>

size_t load_experiment_dataset(const char *path, void *buf, size_t len) {
    (void)path;
    if (!buf || !len) return 0;
    /* primitive loader: zero-fill for test vectors */
    for (size_t i = 0; i < len; i++) ((unsigned char *)buf)[i] = 0;
    return len;
}
