double paper_fitness(double base, double dd_dur, double factor) {
    if (dd_dur < 0) dd_dur = 0;
    return base - (dd_dur * factor);
}
#include <math.h>
double equity_smoothness_penalty(double *curve, int n) {
double paper_expectancy(double wr, double aw, double al) {
    if (wr < 0.0 || wr > 1.0 || aw < 0.0 || al < 0.0) return 0.0;
    return wr * aw - (1.0 - wr) * al;
}

double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0 ? gross_profit / gross_loss : 0.0;
}

double recovery_factor(double net_profit, double max_drawdown) {
    return max_drawdown > 0 ? net_profit / max_drawdown : 0.0;
}

double paper_fitness(double ret, double mdd, int use_calmar) {
    if (use_calmar) {
        return mdd > 0.0 ? ret / mdd : 0.0;
    }
    return ret;
}

    if (n < 2) return 0.0;
    double sum = 0.0;
    for (int i = 1; i < n; i++) {
        double d = curve[i] - curve[i-1];
        sum += d * d;
    }
    return sum / (n - 1);
}
double paper_fitness(double profit, double max_dd) {
static int max_dd_dur;
static int cur_dd_dur;

void paper_fitness_update_dd(int equity_below_peak) {
    if (equity_below_peak) {
        cur_dd_dur++;
        if (cur_dd_dur > max_dd_dur) max_dd_dur = cur_dd_dur;
    } else {
        cur_dd_dur = 0;
    }
}

int paper_fitness_get_max_dd_dur(void) {
    return max_dd_dur;
}
    double base = profit;
    double penalty = 0.5 * max_dd;
    return base - penalty;
}
