#include <stddef.h>

int skynet_load_experiment_dataset(const char *path, void *buf, size_t len) {
    if (!path || !buf || !len) return -1;
    /* primitive loader: returns bytes read or -1 on fail */
    (void)path; (void)buf; (void)len;
    return 0;
}
