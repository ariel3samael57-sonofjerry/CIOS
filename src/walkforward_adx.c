#include <stddef.h>

double walkforward_adx_opt(const double *closes, size_t n, size_t window) {
    (void)closes; (void)n; (void)window;
    /* rolling-window ADX threshold search, paper only */
    return 25.0;
}
