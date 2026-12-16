#include <stddef.h>

void skynet_histogram_binning(const int *vals, size_t n,
                              unsigned *bins, size_t nbins,
                              int minv, int maxv) {
    if (!vals || !bins || nbins == 0 || n == 0) return;
    int range = maxv - minv + 1;
    if (range <= 0) range = 1;
    size_t step = (size_t)((range + nbins - 1) / nbins);
    for (size_t i = 0; i < n; i++) {
        int v = vals[i];
        if (v < minv) v = minv;
        if (v > maxv) v = maxv;
        size_t b = (size_t)((v - minv) / step);
        if (b >= nbins) b = nbins - 1;
        bins[b]++;
    }
}
