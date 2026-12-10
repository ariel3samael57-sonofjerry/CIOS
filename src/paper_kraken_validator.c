#include <stdint.h>
int validate_paper_feed(const int64_t *ts, const double *px, int n) {
    if (n < 2) return 0;
    for (int i = 1; i < n; i++) {
        if (ts[i] <= ts[i-1]) return 0; /* gap or dup */
        double d = px[i] - px[i-1];
        if (d < -0.1 || d > 0.1) return 0; /* outlier */
    }
    return 1;
}
