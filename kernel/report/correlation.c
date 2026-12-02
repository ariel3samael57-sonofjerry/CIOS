/* SPDX-License-Identifier: Apache-2.0 */
#include <stddef.h>
#include <stdint.h>
#include <math.h>
#include "report.h"

static double mean(const double *x, size_t n)
{
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += x[i];
    return n ? sum / n : 0.0;
}

static double stddev(const double *x, size_t n, double m)
{
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = x[i] - m;
        sum += d * d;
    }
    return n > 1 ? sqrt(sum / (n - 1)) : 0.0;
}

int report_correlation_matrix(const double **series, size_t n_series, size_t n_points,
                              double *out_matrix, size_t ldim)
{
    if (!series || !out_matrix || n_series == 0 || n_points < 2 || ldim < n_series)
        return -1;

    double *means = (double *)alloca(n_series * sizeof(double));
    double *stds  = (double *)alloca(n_series * sizeof(double));

    for (size_t i = 0; i < n_series; i++) {
        means[i] = mean(series[i], n_points);
        stds[i]  = stddev(series[i], n_points, means[i]);
    }

    for (size_t i = 0; i < n_series; i++) {
        for (size_t j = 0; j < n_series; j++) {
            if (i == j) {
                out_matrix[i * ldim + j] = 1.0;
                continue;
            }
            if (stds[i] == 0.0 || stds[j] == 0.0) {
                out_matrix[i * ldim + j] = 0.0;
                continue;
            }
            double cov = 0.0;
            for (size_t k = 0; k < n_points; k++) {
                cov += (series[i][k] - means[i]) * (series[j][k] - means[j]);
            }
            cov /= (n_points - 1);
            out_matrix[i * ldim + j] = cov / (stds[i] * stds[j]);
        }
    }
    return 0;
}

int report_correlation_to_json(const double *matrix, size_t n, char *buf, size_t buflen)
{
    if (!matrix || !buf || buflen < 4) return -1;
    size_t off = 0;
    off += snprintf(buf + off, buflen - off, "[");
    for (size_t i = 0; i < n; i++) {
        if (i) off += snprintf(buf + off, buflen - off, ",");
        off += snprintf(buf + off, buflen - off, "[");
        for (size_t j = 0; j < n; j++) {
            if (j) off += snprintf(buf + off, buflen - off, ",");
            off += snprintf(buf + off, buflen - off, "%.6f", matrix[i * n + j]);
        }
        off += snprintf(buf + off, buflen - off, "]");
        if (off >= buflen - 1) return -1;
    }
    off += snprintf(buf + off, buflen - off, "]");
    return off < buflen ? (int)off : -1;
}
