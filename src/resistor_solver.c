/* SPDX-License-Identifier: MIT */
/* Resistor network solver for engineering app.
 * Computes equivalent resistance for series or parallel connection.
 * Parameters:
 *   res   - pointer to array of resistances (ohms)
 *   n     - number of elements
 *   series - non-zero for series, zero for parallel
 * Returns:
 *   Equivalent resistance, or 0.0 if n == 0 or invalid (e.g., zero resistance in parallel).
 */
#include <stddef.h>

double solve_resistor_network(const double *res, size_t n, int series)
{
    double total = 0.0;
    if (n == 0 || res == (const double *)0) {
        return 0.0;
    }
    if (series) {
        for (size_t i = 0; i < n; ++i) {
            total += res[i];
        }
        return total;
    } else {
        double inv_sum = 0.0;
        for (size_t i = 0; i < n; ++i) {
            if (res[i] == 0.0) {
                return 0.0; /* short circuit */
            }
            inv_sum += 1.0 / res[i];
        }
        if (inv_sum == 0.0) {
            return 0.0;
        }
        return 1.0 / inv_sum;
    }
}
