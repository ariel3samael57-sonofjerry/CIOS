/* Paper-only pairwise return correlation (job #2570). No live data. */
#ifndef CIOS_PAPER_CORRELATION_H
#define CIOS_PAPER_CORRELATION_H

#include <stddef.h>

/* returns is row-major [n_periods][n_assets]. out_corr is [n_assets][n_assets].
 * Pearson correlation with sample statistics; a constant series gets 0.
 * Returns 0 on success, -1 on bad arguments (including n_periods < 2). */
int cios_compute_correlation(const double *returns, size_t n_assets, size_t n_periods,
                             double *out_corr);

/* 1 when some off-diagonal |corr| > limit (worst pair in *out_i < *out_j),
 * 0 when within the limit, -1 on bad arguments (NULL, n_assets 0, limit < 0 or NaN). */
int cios_correlation_limit_breached(const double *corr, size_t n_assets, double limit,
                                    size_t *out_i, size_t *out_j);

#endif
