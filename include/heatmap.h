#ifndef HEATMAP_H
#define HEATMAP_H

#include <stddef.h>

/**
 * generate_heatmap_html - Create an HTML heatmap from a correlation matrix.
 * @corr: Pointer to a square matrix of size n*n stored row‑major.
 * @n:    Dimension of the matrix (number of indicators).
 * @filename: Path to the output HTML file.
 *
 * Returns 0 on success, non‑zero on failure.
 */
int generate_heatmap_html(const float *corr, size_t n, const char *filename);

#endif /* HEATMAP_H */
