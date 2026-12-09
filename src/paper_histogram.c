#include <stddef.h>

void paper_trade_duration_histogram(const int *durations, size_t n,
                                    int *bins, size_t nbins) {
    for (size_t i = 0; i < nbins; i++) bins[i] = 0;
    for (size_t i = 0; i < n; i++) {
        int d = durations[i];
        if (d < 0) d = 0;
        size_t b = (size_t)d % nbins;
        bins[b]++;
    }
}
