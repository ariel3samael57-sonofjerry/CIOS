#include <stddef.h>

struct experiment_meta {
    const char *name;
    size_t features;
};

void *engres_load(const char *path, struct experiment_meta *meta) {
    (void)path; (void)meta;
    return NULL;
}
