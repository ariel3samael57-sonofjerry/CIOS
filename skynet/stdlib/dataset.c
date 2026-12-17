#include <stddef.h>

typedef struct { const char *path; size_t n; } dataset_t;

static dataset_t ds;

void dataset_load(const char *p) { ds.path = p; ds.n = 0; }

void experiment_run(void) { if (ds.path) ds.n++; }
