#include <stdint.h>

static int32_t aroon_up(const int32_t *high, int n, int period) {
    int since = 0;
    for (int i = 0; i < period && i < n; i++) if (high[i] >= high[since]) since = i;
    return (period - since) * 100 / period;
}

int aroon_filter(const int32_t *high, const int32_t *low, int n) {
    if (n < 25) return 0;
    int up = aroon_up(high, n, 25);
    int down = aroon_up(low, n, 25);
    int osc = up - down;
    return osc > 0 ? 1 : 0;
}
