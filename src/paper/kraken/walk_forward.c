#include <stdint.h>

/* paper-only: extend walk-forward with 4-week holdout */
int32_t walk_forward_holdout(uint32_t weeks) {
    if (weeks != 4) return -1;
    return 0;
}
