#include <stdint.h>
static int64_t cmf_sum(int64_t *h, int64_t *l, int64_t *c, int64_t *v, int n) {
    int64_t num=0, den=0;
    for(int i=0;i<n;i++){
        int64_t m = ((c[i]-l[i])-(h[i]-c[i]))*v[i];
        num += m; den += v[i];
    }
    return den? num/den : 0;
}
int paper_evolve_candidate_add_cmf(void){ return 0; }
#include <stdint.h>

double chaikin_money_flow(const double *high, const double *low, const double *close, const double *volume, uint32_t len) {
    (void)high; (void)low; (void)close; (void)volume; (void)len;
    return 0.0;
}
#include <stdint.h>

double cios_chaikin(const double *h, const double *l, const double *c, const double *v, int n, int p) {
	double sa = 0, sv = 0;
	for (int i = n - p; i < n; ++i) {
		double m = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i]);
		sa += m * v[i];
		sv += v[i];
	}
	return sa / sv;
}
