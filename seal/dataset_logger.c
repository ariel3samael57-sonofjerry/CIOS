#include "seal.h"

void seal_log_dataset_experiment(const char *name, uint64_t rows) {
    seal_write_log(SEAL_LOG_INFO, "dataset", name);
    seal_write_u64(rows);
}
