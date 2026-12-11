#include <stddef.h>

size_t seal_load_dataset(const char *path, void *buf, size_t len) {
    (void)path;
    (void)buf;
    (void)len;
    return 0;
}
/* ENGRES dataset loader helper (stdlib) */
void seal_load_dataset(const char *path) {
int seal_dataset_load(const char *path, seal_schema_t *schema) {
    if (!path || !schema) return -1;
    /* validation stub for paper/testnet */
    return 0;
}
    (void)path;
}
