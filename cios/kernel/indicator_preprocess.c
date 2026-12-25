#include <math.h>
#include <stdint.h>

typedef struct {
    double mean;
    double std_dev;
} zscore_stats_t;

int zscore_compute_stats(const double *data, size_t n, zscore_stats_t *out) {
    if (!data || !out || n == 0) return -1;
    
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += data[i];
    }
    double mean = sum / (double)n;
    out->mean = mean;

    double sq_sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double diff = data[i] - mean;
        sq_sum += diff * diff;
    }
    double variance = sq_sum / (double)n;
    double std_dev = sqrt(variance);
    out->std_dev = std_dev;

    return 0;
}

int zscore_normalize(const double *data, size_t n, const zscore_stats_t *stats, double *out) {
    if (!data || !stats || !out || n == 0) return -1;
    if (stats->std_dev < 1e-12) {
        for (size_t i = 0; i < n; i++) {
            out[i] = 0.0;
        }
        return 0;
    }

    for (size_t i = 0; i < n; i++) {
        out[i] = (data[i] - stats->mean) / stats->std_dev;
    }

    return 0;
}

int indicator_preprocess_zscore(const double *data, size_t n, double *out) {
    zscore_stats_t stats;
    if (zscore_compute_stats(data, n, &stats) != 0) return -1;
    return zscore_normalize(data, n, &stats, out);
}
