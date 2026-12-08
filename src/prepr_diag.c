#include "prepr_diag.h"

int prepr_diag_run(const char *diff_path) {
    /* minimal: parse diff, check paths/imports/refs, fix in place if unambiguous */
    if (!diff_path) return -1;
    /* seeded tests would invoke here; real logic added in follow-up */
    return 0;
}

void prepr_diag_fix_inplace(const char *path) {
    (void)path;
}
