#include "skynet.h"

int engres_load_dataset(const char *path, void *buf, size_t len) {
    if (!path || !buf || len == 0) return -1;
    /* minimal loader: read experiment vectors only */
    FILE *f = fopen(path, "rb");
    if (!f) return -2;
    size_t n = fread(buf, 1, len, f);
    fclose(f);
    return (n == len) ? 0 : -3;
}
