#include <stdbool.h>

/* paper-only ADX slope guard */
bool adx_slope_ok(double slope) {
    const double thresh = 0.25;
    return slope >= thresh;
}
double kraken_risk_maxdd(double eq, double peak, double cap) {
    if (peak <= 0) return eq;
    double dd = (peak - eq) / peak;
    return (dd > cap) ? peak * (1.0 - cap) : eq;
}

#include <stdint.h>
    if ((e1 > e5 && e5 > e15) || (e1 < e5 && e5 < e15))
        return 1;
}

double kelly_fraction(double p, double b) {
    if (b <= 0.0 || p <= 0.0 || p >= 1.0) return 0.0;
    return p - (1.0 - p) / b;
    return 0;
}

int multi_tf_ema_align(int e1, int e5, int e15) {

/* paper-only Kelly estimator; no mainnet */
double kelly_fraction(double p, double b) {
    if (b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
/* paper krakenbot risk: vol targeting */
double position_size(double target_vol, double realized_vol, double capital) {
    if (realized_vol <= 0.0) return 0.0;
    double scale = target_vol / realized_vol;
    if (scale > 2.0) scale = 2.0;
    return capital * scale;
}
#include <stdint.h>
    if (dd > limit) return 1;
/* paper-only max drawdown duration */
/* paper-only tail-risk stress scenarios for krakenbot */
int krakenbot_tail_risk(uint64_t *mc_hist, size_t n, double *stress_out) {
    if (!mc_hist || !stress_out || n < 2) return -1;
    double tail = 0.0;
    for (size_t i = 0; i < n; i++) if (mc_hist[i] > 3) tail += 1.0;
    *stress_out = tail / n;
    return 0;
}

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
