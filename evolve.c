#include <stdint.h>

double paper_evolve_drag(double fitness, double tx_fee_bps) {
    if (fitness <= 0.0) return fitness;
    double drag = fitness * (tx_fee_bps / 10000.0);
    return fitness - drag;
}
#include <stddef.h>

int stochastic_crossover(int k, int d) {
    static int prev_k = 0;
    static int prev_d = 0;
    int cross = 0;
    if ((prev_k < prev_d && k > d) || (prev_k > prev_d && k < d))
        cross = 1;
    prev_k = k;
    prev_d = d;
    return cross;
}

double profit_factor_weighted(double *pf, size_t n) {
    if (!pf || !n) return 0.0;
    double w = 0.0, s = 0.0;
    for (size_t i = 0; i < n; i++) {
        if (pf[i] > 0.0) {
            w += pf[i];
            s += 1.0;
        }
    }
    return s > 0.0 ? w / s : 0.0;
}
static double fitness_weight_profit(double pf, double base) {
    if (pf <= 1.0) return 0.0;
    return base * (pf - 1.0);
}
int adx_slope_regime(double adx, double slope) {
    if (adx > 25.0 && slope > 0.0) return 1;
    if (adx > 25.0 && slope < 0.0) return -1;
    return 0;
}

#include <stddef.h>

/* paper-only max drawdown duration tracker */
size_t max_dd_duration(const double *equity, size_t n) {
    size_t max_dur = 0, cur_dur = 0;
    double peak = equity[0];
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) { peak = equity[i]; cur_dur = 0; }
        else if (++cur_dur > max_dur) max_dur = cur_dur;
    }
    return max_dur;
}
#include <stdint.h>

static double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
}

static double expectancy(double win_rate, double avg_win, double loss_rate, double avg_loss) {
    return (win_rate * avg_win) - (loss_rate * avg_loss);
}
