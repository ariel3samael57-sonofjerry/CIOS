#include <stddef.h>

/* paper-only triple-barrier labeler (pt/sl/time) */
int cios_triple_barrier(const double *px, size_t n,
                        double pt, double sl, size_t max_hold,
                        int *labels) {
    if (!px || !labels || n < 2) return -1;
    for (size_t i = 0; i < n; ++i) {
        double entry = px[i];
        int lab = 0;
        for (size_t j = i + 1; j < n && j < i + max_hold; ++j) {
            double ret = (px[j] - entry) / entry;
            if (ret >= pt) { lab = 1; break; }
            if (ret <= -sl) { lab = -1; break; }
        }
        labels[i] = lab;
    }
    return 0;
}
