#include <stddef.h>

void donchian_channel(const double *high, const double *low, size_t len,
                      size_t period, double *upper, double *lower, double *mid) {
    if (!high || !low || !upper || !lower || !mid || period == 0 || len < period)
        return;
    for (size_t i = period - 1; i < len; ++i) {
        double maxh = high[i], minh = low[i];
        for (size_t j = 1; j < period; ++j) {
            if (high[i - j] > maxh) maxh = high[i - j];
            if (low[i - j] < minh) minh = low[i - j];
        }
        upper[i] = maxh;
        lower[i] = minh;
        mid[i] = (maxh + minh) * 0.5;
    }
}
