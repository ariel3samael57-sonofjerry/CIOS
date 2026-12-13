#include <stddef.h>

typedef struct { size_t n; void *data; } dataset_t;

dataset_t dataset_load(const char *path) {
    (void)path; dataset_t d = {0}; return d;
}

void experiment_run(dataset_t ds) {
    (void)ds;
}
#include <seal.h>

int seal_load_experiment_dataset(const char *path) {
    (void)path;
    return 0;
}
