#include <stdint.h>
static int32_t ema_periods[] = {5,8,13,21};
int32_t walkforward_ema_sweep(const double *prices, size_t n, double *out_sharpe) {
    if (!prices || n < 50 || !out_sharpe) return -1;
    double best = -1e9; int32_t best_p = ema_periods[0];
    for (size_t p = 0; p < 4; p++) {
        int32_t per = ema_periods[p];
        double ema = prices[0]; double ret_sum = 0, sq = 0; size_t cnt = 0;
        for (size_t i = 1; i < n; i++) {
            ema = ema * (per-1.0)/per + prices[i]/per;
            if (i > per) {
                double r = (prices[i] - ema) / ema;
                ret_sum += r; sq += r*r; cnt++;
            }
        }
        double sharpe = (cnt>0) ? ret_sum / (cnt ? (sq/cnt) : 1) : -1;
        if (sharpe > best) { best = sharpe; best_p = per; }
    }
    *out_sharpe = best; return best_p;
}
