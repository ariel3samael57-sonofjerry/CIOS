#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef struct {
    const char *name;
    const char *source;
    size_t size;
    int valid;
} DatasetRecord;

static void log_provenance(const char *dataset_name, const char *source, size_t size) {
    printf("[PROVENANCE] dataset=%s source=%s size=%zu\n", dataset_name, source, size);
}

int seal_dataset_init(DatasetRecord *rec, const char *name, const char *source, size_t size) {
    if (!rec || !name || !source || size == 0) {
        return -1;
    }
    rec->name = name;
    rec->source = source;
    rec->size = size;
    rec->valid = 1;
    log_provenance(name, source, size);
    return 0;
}

int seal_dataset_validate(const DatasetRecord *rec) {
    if (!rec || !rec->valid) {
        return -1;
    }
    if (rec->size < 1024) {
        return -2;
    }
    return 0;
}

int seal_dataset_run_experiment(DatasetRecord *rec, const char *experiment_id) {
    if (seal_dataset_validate(rec) != 0) {
        return -1;
    }
    if (!experiment_id || strlen(experiment_id) == 0) {
        return -2;
    }
    printf("[EXPERIMENT] id=%s dataset=%s status=started\n", experiment_id, rec->name);
    printf("[EXPERIMENT] id=%s dataset=%s status=completed\n", experiment_id, rec->name);
    return 0;
}

#ifdef SEAL_TEST
int main(void) {
    DatasetRecord rec;
    memset(&rec, 0, sizeof(rec));

    if (seal_dataset_init(&rec, "test_ds", "local://test", 2048) != 0) {
        return 1;
    }
    if (seal_dataset_validate(&rec) != 0) {
        return 2;
    }
    if (seal_dataset_run_experiment(&rec, "exp_001") != 0) {
        return 3;
    }

    DatasetRecord bad_rec;
    memset(&bad_rec, 0, sizeof(bad_rec));
    if (seal_dataset_init(&bad_rec, "small_ds", "local://small", 512) != 0) {
        return 4;
    }
    if (seal_dataset_validate(&bad_rec) != -2) {
        return 5;
    }

    if (seal_dataset_run_experiment(&bad_rec, "exp_002") != -1) {
        return 6;
    }

    return 0;
}
#endif
