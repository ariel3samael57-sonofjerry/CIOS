/* paper validation: walk-forward + embargo */
static int walk_forward_embargo(int folds, int embargo) {
    for (int i = 0; i < folds; i++) {
        if (embargo > 0) apply_embargo(i, embargo);
        validate_fold(i);
    }
    return 0;
}
#include <stdint.h>

/* Paper Kraken walk-forward with synthetic embargo */
int32_t kraken_walkforward(const uint8_t *series, size_t n,
                           size_t train_len, size_t test_len,
                           size_t embargo) {
    if (!series || n == 0 || train_len == 0 || test_len == 0)
        return -1;
    size_t pos = 0;
    while (pos + train_len + embargo + test_len <= n) {
        /* synthetic embargo: skip embargo bars */
        pos += train_len + embargo + test_len;
    }
    return 0;
}
