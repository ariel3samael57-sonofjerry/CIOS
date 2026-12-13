// paper-only; no mainnet, no keys
static const double fib_retrace[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

void fib_levels(double high, double low, double out[7]) {
    double diff = high - low;
    for (int i = 0; i < 7; i++) out[i] = high - diff * fib_retrace[i];
}
#include <stdint.h>

void fib_retrace(double high, double low, double *levels, int n) {
    static const double ratios[] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
    double diff = high - low;
    for (int i = 0; i < n && i < 7; i++) {
        levels[i] = high - diff * ratios[i];
    }
}
static double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

void paper_krakenbot_fib_retrace(double high, double low, double *out)
{
	double range = high - low;
	for (int i = 0; i < 7; i++)
		out[i] = high - range * fib_levels[i];
}
