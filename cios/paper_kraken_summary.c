#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef struct {
    double pnl;
    double max_drawdown;
    double sharpe;
    double win_rate;
    int trades;
} MonthlyMetrics;

typedef struct {
    double pnl;
    int wins;
    int total;
    double peak;
    double max_dd;
    double sum_ret;
    double sum_sq_ret;
} Accumulator;

static void acc_init(Accumulator *a) {
    a->pnl = 0.0;
    a->wins = 0;
    a->total = 0;
    a->peak = 0.0;
    a->max_dd = 0.0;
    a->sum_ret = 0.0;
    a->sum_sq_ret = 0.0;
}

static void acc_update(Accumulator *a, double trade_pnl, double equity) {
    a->pnl += trade_pnl;
    a->total++;
    if (trade_pnl > 0) a->wins++;
    
    if (equity > a->peak) a->peak = equity;
    if (a->peak > 0) {
        double dd = (a->peak - equity) / a->peak;
        if (dd > a->max_dd) a->max_dd = dd;
    }
    
    double ret = trade_pnl / 10000.0;
    a->sum_ret += ret;
    a->sum_sq_ret += ret * ret;
}

static MonthlyMetrics acc_finalize(const Accumulator *a) {
    MonthlyMetrics m;
    m.pnl = a->pnl;
    m.max_drawdown = a->max_dd;
    m.trades = a->total;
    
    if (a->total > 0) {
        m.win_rate = (double)a->wins / (double)a->total;
        double mean = a->sum_ret / a->total;
        double var = (a->sum_sq_ret / a->total) - (mean * mean);
        if (var < 0) var = 0;
        double std = sqrt(var);
        if (std > 0) {
            m.sharpe = (mean / std) * sqrt(252.0);
        } else {
            m.sharpe = 0.0;
        }
    } else {
        m.win_rate = 0.0;
        m.sharpe = 0.0;
    }
    return m;
}

int generate_monthly_summary(const char *month_str, const double *trade_pnls, const double *equities, int count, FILE *out) {
    if (!month_str || !out) return -1;
    if (count > 0 && (!trade_pnls || !equities)) return -1;

    Accumulator acc;
    acc_init(&acc);

    for (int i = 0; i < count; i++) {
        acc_update(&acc, trade_pnls[i], equities[i]);
    }

    MonthlyMetrics m = acc_finalize(&acc);

    fprintf(out, "Month: %s\n", month_str);
    fprintf(out, "Total PnL: %.2f\n", m.pnl);
    fprintf(out, "Max Drawdown: %.2f%%\n", m.max_drawdown * 100.0);
    fprintf(out, "Sharpe Ratio: %.2f\n", m.sharpe);
    fprintf(out, "Win Rate: %.2f%%\n", m.win_rate * 100.0);
    fprintf(out, "Trades: %d\n", m.trades);

    return 0;
}

#ifdef CIOS_TEST
#include <assert.h>

void test_summary(void) {
    double pnls[] = {100.0, -50.0, 200.0};
    double eqs[] = {10100.0, 10050.0, 10250.0};
    char buf[256];
    FILE *f = fmemopen(buf, sizeof(buf), "w");
    int rc = generate_monthly_summary("2026-11", pnls, eqs, 3, f);
    assert(rc == 0);
    fclose(f);
    assert(strstr(buf, "Total PnL: 250.00") != NULL);
    assert(strstr(buf, "Trades: 3") != NULL);
}

int main(void) {
    test_summary();
    return 0;
}
#endif

#include <math.h>
