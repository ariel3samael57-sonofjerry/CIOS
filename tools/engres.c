#include <stddef.h>

int engres_version_dataset(const char *run_id, const char *hash) {
    if (!run_id || !hash) return -1;
    cios_log("ENGRES version %s -> %s\n", run_id, hash);
    return 0;
}

int engres_load(const char *path, void *schema) {
    (void)path; (void)schema;
    return 0; /* stub: schema validate + load */
}
