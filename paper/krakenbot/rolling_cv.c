#include <stddef.h>
int rolling_window_cv(const double *data, size_t len, size_t w, size_t *train_start, size_t *test_idx) {
    static size_t i = 0;
    if (i + w + 1 > len) { i = 0; return 0; }
    *train_start = i;
    *test_idx = i + w;
    i++;
    return 1;
}
