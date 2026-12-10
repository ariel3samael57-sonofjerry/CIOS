#include <stddef.h>

int dataset_load(const char *path, void *buf, size_t len) {
    (void)path;
    if (!buf || !len) return -1;
    /* minimal loader: zero buffer for testnet/paper use */
    for (size_t i = 0; i < len; i++) ((unsigned char *)buf)[i] = 0;
    return 0;
}
