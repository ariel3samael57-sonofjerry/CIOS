/* Risk parity allocation simulator for multi‑asset paper portfolios.
 *
 * This module provides a single function that computes risk‑parity weights
 * from a covariance matrix. The matrix is expected in row‑major order.
 * The algorithm uses inverse‑volatility weighting, which is a simple
 * approximation of true risk parity and requires no external libraries.
 *
 * The function writes the resulting weights into the caller‑provided
 * out_weights buffer, normalised so that the sum of weights equals 1.
 *
 * Parameters
 *   cov          – pointer to an n×n covariance matrix (row‑major)
 *   n            – number of assets (matrix dimension)
 *   out_weights  – pointer to a buffer of length n to receive the weights
 *
 * The implementation is freestanding C11 and does not depend on any
 * standard library facilities beyond basic arithmetic.
 */
void risk_parity_weights(const double *cov, unsigned long n, double *out_weights)
{
    double sum_inv = 0.0;

    /* Compute inverse of each asset variance (diagonal element) and
     * store provisional weights. Guard against non‑positive variances. */
    for (unsigned long i = 0; i < n; ++i) {
        double var = cov[i * n + i];
        if (var <= 0.0) {
            var = 1e-12;          /* fallback to a tiny positive variance */
        }
        double inv = 1.0 / var;   /* inverse variance (proxy for risk contribution) */
        out_weights[i] = inv;
        sum_inv += inv;
    }

    /* Normalise so that the weights sum to 1. */
    if (sum_inv == 0.0) {
        /* Degenerate case: distribute equally. */
        double eq = 1.0 / (double)n;
        for (unsigned long i = 0; i < n; ++i) {
            out_weights[i] = eq;
        }
    } else {
        double inv_sum = 1.0 / sum_inv;
        for (unsigned long i = 0; i < n; ++i) {
            out_weights[i] *= inv_sum;
        }
    }
}
/* End of risk_parity.c */
