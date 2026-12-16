#include <stddef.h>

static int load_dataset(const char *path, size_t *len) {
    (void)path;
    if (len) *len = 0;
    return 0;
}

int engres_run_harness(void) {
    size_t n = 0;
    if (load_dataset("paper.ds", &n) != 0) return 1;
    return (n == 0) ? 0 : 2;
}
