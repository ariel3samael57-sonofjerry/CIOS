#include <stdint.h>

static inline double stoch(double c, double ph, double pl) {
	if (ph == pl) return 50.0;
	return 100.0 * (c - pl) / (ph - pl);
}
#include <stdint.h>
static inline int32_t stoch_cross(const int32_t *hi, const int32_t *lo, const int32_t *cl, int n, int k, int d) {
    if (n < k + d) return 0;
    int32_t hh = hi[0], ll = lo[0];
    for (int i = 1; i < k; i++) { if (hi[i] > hh) hh = hi[i]; if (lo[i] < ll) ll = lo[i]; }
    int32_t pk = (cl[0] - ll) * 10000 / (hh - ll + 1);
    int32_t pd = pk;
    for (int i = 1; i < d; i++) pd = (pd * (d - 1) + pk) / d;
    int32_t pk1 = (cl[1] - ll) * 10000 / (hh - ll + 1);
    return (pk > pd && pk1 <= pd) ? 1 : (pk < pd && pk1 >= pd) ? -1 : 0;
}
#include <stdbool.h>

bool stoch_crossover(double k, double d, double prev_k, double prev_d) {
    if (prev_k <= prev_d && k > d) return true;
    if (prev_k >= prev_d && k < d) return true;
    return false;
}
