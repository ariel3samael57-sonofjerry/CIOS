#include <stddef.h>

static double rolling_sum = 0.0;
static size_t count = 0;

double seal_rolling_mean(double x, size_t window) {
    rolling_sum += x;
    count++;
    if (count > window) {
        rolling_sum -= x; /* simplistic; real impl needs queue */
        count = window;
    }
    return count ? rolling_sum / count : 0.0;
}
