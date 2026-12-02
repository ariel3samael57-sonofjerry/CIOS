#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t major;
    uint32_t minor;
    uint32_t patch;
    char checksum[32];
} DatasetVersion;

typedef struct {
    DatasetVersion version;
    uint64_t timestamp;
    char experiment_id[64];
    int status;
} ExperimentLogEntry;

int dataset_version_init(DatasetVersion *dv, uint32_t major, uint32_t minor, uint32_t patch) {
    if (!dv) return -1;
    dv->major = major;
    dv->minor = minor;
    dv->patch = patch;
    for (size_t i = 0; i < 32; i++) dv->checksum[i] = 0;
    return 0;
}

int experiment_logger_init(ExperimentLogEntry *log, const char *exp_id, uint64_t ts) {
    if (!log || !exp_id) return -1;
    log->version.major = 0;
    log->version.minor = 0;
    log->version.patch = 0;
    log->timestamp = ts;
    log->status = 0;
    size_t len = 0;
    while (exp_id[len] && len < 63) {
        log->experiment_id[len] = exp_id[len];
        len++;
    }
    log->experiment_id[len] = 0;
    return 0;
}

int experiment_logger_record(ExperimentLogEntry *log, int status) {
    if (!log) return -1;
    log->status = status;
    return 0;
}
