#include <stdint.h>

void gen_synth_prices(double *p, int n, double s) {
	for (int i = 0; i < n; i++) {
		double t = (double)i;
		p[i] = s + 0.5 * t + 0.01 * t * t;
	}
}
void synth_price_series(double *p, int n, double s, double v) {
    if (n < 1) return;
    p[0] = s;
    for (int i = 1; i < n; ++i) {
        double r = ((i * 17 + 3) % 1000 - 500) / 10000.0 * v;
        p[i] = p[i-1] * (1.0 + r);
        if (p[i] < 0.01) p[i] = 0.01;
    }
}
