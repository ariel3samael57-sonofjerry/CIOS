#include <stdint.h>

/* paper-only walk-forward monthly split */
int32_t walk_forward_monthly_split(uint32_t months, uint32_t *train_end, uint32_t *test_start) {
    if (months < 2) return -1;
    *train_end = months / 2;
    *test_start = *train_end;
    return 0;
}
