#include <stdio.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    char name[64];
    char model[32];
    uint64_t timestamp;
    int success;
} ExperimentMeta;

int seal_export_experiment_meta(const ExperimentMeta *meta, FILE *out) {
    if (!meta || !out) return -1;
    if (meta->name[0] == '\0') return -1;

    fprintf(out, "name=%s\n", meta->name);
    fprintf(out, "model=%s\n", meta->model);
    fprintf(out, "timestamp=%llu\n", (unsigned long long)meta->timestamp);
    fprintf(out, "success=%d\n", meta->success ? 1 : 0);

    return 0;
}

int seal_validate_experiment_meta(const ExperimentMeta *meta) {
    if (!meta) return -1;
    if (strlen(meta->name) >= 64) return -1;
    if (strlen(meta->model) >= 32) return -1;
    if (meta->success < 0 || meta->success > 1) return -1;
    return 0;
}

#ifdef SEAL_TEST
#include <assert.h>
int main(void) {
    ExperimentMeta m = {
        .name = "exp_001",
        .model = "gemini",
        .timestamp = 1700000000ULL,
        .success = 1
    };
    assert(seal_validate_experiment_meta(&m) == 0);
    FILE *f = fopen("test_out.txt", "w");
    assert(f);
    assert(seal_export_experiment_meta(&m, f) == 0);
    fclose(f);
    return 0;
}
#endif
