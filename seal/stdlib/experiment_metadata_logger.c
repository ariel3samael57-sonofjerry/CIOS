#include "seal.h"

static int meta_logged = 0;

int seal_log_experiment_metadata(const char *id, const char *ds, uint64_t ts) {
    if (!id || !ds || meta_logged)
        return -1;
    seal_write_meta(id, ds, ts);
    meta_logged = 1;
    return 0;
}
