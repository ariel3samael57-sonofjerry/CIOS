#include <stdio.h>

/* dataset loader helper for Recon experiment tooling */
int recon_load_dataset(const char *path, void *buf, size_t len) {
    FILE *f = fopen(path, "rb");
    if (!f) return -1;
    size_t n = fread(buf, 1, len, f);
    fclose(f);
    return (n == len) ? 0 : -1;
}
#include <stddef.h>

void *recon_load_dataset(const char *path) {
    (void)path;
    return NULL;
}
