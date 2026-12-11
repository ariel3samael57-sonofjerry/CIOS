#include <stdint.h>
double kraken_vol_target(double tgt_vol, double cur_vol, double equity) {
    if (cur_vol <= 0.0) return 0.0;
    double scale = tgt_vol / cur_vol;
    if (scale < 0.0) scale = 0.0;
    return scale * equity;
}
#include <stddef.h>

/* risk parity weights via inverse-vol (paper only) */
void kraken_risk_parity(const double *vols, double *weights, size_t n)
{
	if (!vols || !weights || n == 0)
		return;
	double sum = 0.0;
	for (size_t i = 0; i < n; i++) {
		double v = vols[i] > 0.0 ? 1.0 / vols[i] : 0.0;
		weights[i] = v;
		sum += v;
	}
	if (sum > 0.0)
		for (size_t i = 0; i < n; i++)
			weights[i] /= sum;
}
