#include <stdint.h>

static int ema_cross(int *p, int n, int s, int l) {
    int se = p[0], le = p[0];
    for (int i = 1; i < n; i++) {
        se = (s * p[i] + (100 - s) * se) / 100;
        le = (l * p[i] + (100 - l) * le) / 100;
        if (se > le && se <= le) return 1;
    }
    return 0;
}

int walkforward_ema(int *data, int len, int *params) {
    for (int w = 0; w < len - 200; w += 50) {
        if (ema_cross(data + w, 100, params[0], params[1])) return w;
    }
    return -1;
}
// walk-forward EMA pair opt on paper BTC (C11 freestanding)
static void ema_opt(void) {
    (void)0;
}
