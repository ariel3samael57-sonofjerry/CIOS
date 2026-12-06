#include <stdint.h>
/* paper-only max drawdown duration */
static unsigned max_dd_dur;
static unsigned cur_dd;

void risk_update_dd(int pnl) {
	if (pnl < 0) {
		if (++cur_dd > max_dd_dur)
			max_dd_dur = cur_dd;
	} else {
		cur_dd = 0;
	}
}

unsigned risk_get_max_dd_dur(void) {
	return max_dd_dur;
}

double kelly_size(double p, double b) {
    if (b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
