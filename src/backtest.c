#include <stdint.h>

static double ema(double price, double prev, int period) {
    double k = 2.0 / (period + 1);
    return price * k + prev * (1 - k);
}

int backtest_ema_xover(const double *p1, int n1, const double *p2, int n2,
                       int fast, int slow, double *equity) {
    if (n1 < slow || n2 < slow || !p1 || !p2 || !equity) return -1;
    double e1f = p1[0], e1s = p1[0], e2f = p2[0], e2s = p2[0];
    int pos = 0;
    *equity = 1.0;
    for (int i = 1; i < n1 && i < n2; i++) {
        e1f = ema(p1[i], e1f, fast);
        e1s = ema(p1[i], e1s, slow);
        e2f = ema(p2[i], e2f, fast);
        e2s = ema(p2[i], e2s, slow);
        int sig = (e1f > e1s && e2f > e2s) ? 1 : (e1f < e1s && e2f < e2s) ? -1 : 0;
        if (sig != pos) {
            *equity *= (pos == 0) ? 1.0 : (sig * (p1[i] - p1[i-1]) / p1[i-1] + 1.0);
            pos = sig;
        }
    }
    return 0;
}
/* paper-only walk-forward dual-regime EMA */
static int backtest_ema(double *px, int n, int fast, int slow) {
    double efast=px[0], eslow=px[0]; int pos=0, trades=0;
    for(int i=1;i<n;i++){
        efast=efast*0.9+px[i]*0.1; eslow=eslow*0.95+px[i]*0.05;
        int sig=(efast>eslow)?1:-1;
        if(sig!=pos){pos=sig;trades++;}
    }
    return trades;
}
#include "bar.h"

int backtest_interval_supported(enum bar_interval i) {
	if (i == BAR_15M || i == BAR_1H) return 1;
	return 0;
}
