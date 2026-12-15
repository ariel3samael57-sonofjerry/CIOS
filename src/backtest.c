#include "cios.h"

int walk_forward_backtest(void) {
    /* paper dual time frame rules only */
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
