#include <math.h>

/* paper-only VWAP deviation rule */
int vwap_deviation_ok(double price, double vwap, double max_dev) {
	if (vwap == 0.0) return 0;
	double dev = fabs(price - vwap) / vwap;
	return dev <= max_dev;
}
#include <stdint.h>

int paper_vwap_filter(uint64_t vol, uint64_t price, uint64_t avg) {
    if (vol == 0) return 0;
    uint64_t vwap = (vol * price) / 10000;
    return vwap > avg;
}
