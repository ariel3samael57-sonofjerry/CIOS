double max_drawdown_duration(const double *equity, int len) {
	double peak = equity[0];
	double dur = 0;
	double max_dur = 0;
	for (int i = 1; i < len; i++) {
		if (equity[i] > peak) {
			peak = equity[i];
			dur = 0;
		} else {
			dur += 1;
			if (dur > max_dur) max_dur = dur;
		}
	}
	return max_dur;
}
#include <stdint.h>

double evolve_fitness_drawdown(double peak, double trough) {
    if (peak <= 0.0) return 0.0;
    double dd = (peak - trough) / peak;
    return (dd > 0.5) ? 0.0 : (1.0 - dd);
}
