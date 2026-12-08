#include <stdbool.h>

bool pivot_reversal_confirm(const double *hi, const double *lo, int n) {
    if (n < 5) return false;
    if (hi[n-3] > hi[n-4] && hi[n-3] > hi[n-2] &&
        lo[n-3] < lo[n-4] && lo[n-3] < lo[n-2] &&
        hi[n-1] > hi[n-3]) return true;
    if (lo[n-3] < lo[n-4] && lo[n-3] < lo[n-2] &&
        hi[n-3] > hi[n-4] && hi[n-3] > hi[n-2] &&
        lo[n-1] < lo[n-3]) return true;
    return false;
}
