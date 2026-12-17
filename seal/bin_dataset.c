#include <stddef.h>
static void bin_dataset(const double *data, size_t n, size_t bins, size_t *out) {
    if (!data || !out || !bins) return;
    double minv = data[0], maxv = data[0];
    for (size_t i = 1; i < n; ++i) {
        if (data[i] < minv) minv = data[i];
        if (data[i] > maxv) maxv = data[i];
    }
    double w = (maxv - minv) / bins;
    for (size_t i = 0; i < n; ++i) out[i] = (size_t)((data[i] - minv) / w);
}
