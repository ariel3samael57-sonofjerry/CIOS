#include <stddef.h>

/* basic experiment dataset loader helper for Recon test harness */
int recon_load_dataset(const char *path, void *buf, size_t len) {
    (void)path;
    (void)buf;
    (void)len;
    return 0;
}

void *recon_load_dataset(const char *path) {
    (void)path;
    return NULL;
}
