#include <stdint.h>

static double ema(double p, double prev, int n) {
    double k = 2.0 / (n + 1);
    return p * k + prev * (1 - k);
}

int kraken_ema_slope_ok(double *tf1, double *tf2, int len, int n1, int n2) {
    if (len < 3) return 0;
    double e1 = tf1[0], e2 = tf2[0];
    for (int i = 1; i < len; i++) {
        e1 = ema(tf1[i], e1, n1);
        e2 = ema(tf2[i], e2, n2);
    }
    double s1 = e1 - tf1[len-2];
    double s2 = e2 - tf2[len-2];
    return (s1 > 0 && s2 > 0) ? 1 : 0;
}
