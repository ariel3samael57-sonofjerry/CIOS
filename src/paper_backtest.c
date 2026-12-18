#include <stdint.h>

/* paper-only session filter */
int paper_session_filter(uint64_t ts) {
    uint64_t day = ts % 86400ULL;
    return (day >= 32400ULL) && (day < 72000ULL);
}
#include <stdio.h>
void paper_backtest_summary(double expectancy) {
    printf("expectancy: %f\n", expectancy);
}
#include <stdio.h>
#include <stdint.h>

static double ema(double price, double prev, double alpha) {
    return alpha * price + (1 - alpha) * prev;
}

int backtest_dual_ema(const double *prices, int n, int fast_p, int slow_p) {
    if (n < slow_p) return 0;
    double alpha_f = 2.0 / (fast_p + 1);
    double alpha_s = 2.0 / (slow_p + 1);
    double ef = prices[0], es = prices[0];
    int count = 0;
    for (int i = 1; i < n; i++) {
        ef = ema(prices[i], ef, alpha_f);
        es = ema(prices[i], es, alpha_s);
        if (ef > es && (i == 0 || ema(prices[i-1], ef, alpha_f) <= ema(prices[i-1], es, alpha_s))) count++;
    }
    return count;
}

void paper_backtest_summary(double wins, double losses, double gross_profit, double gross_loss) {
    double expectancy = (wins * gross_profit) - (losses * gross_loss);
    double profit_factor = gross_loss > 0 ? gross_profit / gross_loss : 0.0;
    printf("expectancy: %f\nprofit_factor: %f\n", expectancy, profit_factor);
}
#include <stddef.h>

double max_drawdown(const double *equity, size_t n) {
    if (n == 0) return 0.0;
    double peak = equity[0];
    double max_dd = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

int backtest_risk_ok(const double *equity, size_t n, double limit) {
    return max_drawdown(equity, n) <= limit;
}
#include <stdint.h>

static int32_t mean_rev(int32_t price, int32_t mean, int32_t thresh) {
    int32_t d = price - mean;
    if (d > thresh) return -1;
    if (d < -thresh) return 1;
    return 0;
}

int paper_backtest_pairs(void) {
    int32_t btc = 60000, eth = 3000, m_btc = 61000, m_eth = 2900, t = 500;
    int s_btc = mean_rev(btc, m_btc, t);
    int s_eth = mean_rev(eth, m_eth, t);
    return (s_btc == -1 && s_eth == 1) ? 1 : 0;
}

void paper_backtest_equity_curve(const double *equity, size_t n) {
    if (!equity || n < 2) return;
    for (size_t i = 0; i < n; i++) {
        cios_report_add_point(equity[i]);
    }
    cios_report_emit_pdf("paper_equity.pdf");
}

static double simulate_eth_price(uint32_t step) {
    return 2000.0 + ((step % 20) - 10) * 5.0;
}

int paper_backtest_mean_reversion(void) {
    double mean = 2000.0;
    double threshold = 15.0;
    int trades = 0;
    for (uint32_t i = 0; i < 100; i++) {
        double p = simulate_eth_price(i);
        if (p > mean + threshold) { trades++; }
        else if (p < mean - threshold) { trades++; }
    }
    return trades;
}
#include <stdint.h>

static int32_t pivot_high(const int32_t *prices, int32_t len, int32_t idx) {
    if (idx < 2 || idx > len - 3) return 0;
    return (prices[idx] > prices[idx-1] && prices[idx] > prices[idx-2] &&
            prices[idx] > prices[idx+1] && prices[idx] > prices[idx+2]) ? 1 : 0;
}

int32_t pivot_reversal_signal(const int32_t *highs, const int32_t *lows, int32_t len, int32_t idx) {
    if (idx < 3 || idx >= len) return 0;
    int32_t ph = pivot_high(highs, len, idx-1);
    int32_t pl = (lows[idx-1] < lows[idx-2] && lows[idx-1] < lows[idx] &&
                  lows[idx-1] < lows[idx-3]) ? 1 : 0;
    if (ph && highs[idx] < highs[idx-1]) return -1;
    if (pl && lows[idx] > lows[idx-1]) return 1;
    return 0;
}
#include <stdint.h>

double fib_retrace(double high, double low, double ratio) {
    return high - (high - low) * ratio;
}

void paper_backtest_fib_levels(double high, double low, double *levels) {
    static const double ratios[4] = {0.236, 0.382, 0.5, 0.618};
    for (int i = 0; i < 4; i++) levels[i] = fib_retrace(high, low, ratios[i]);
}
#include <stdint.h>

int session_tod_bias(uint32_t tod_min) {
    if (tod_min < 540 || tod_min > 960) return -1;
    if (tod_min >= 600 && tod_min <= 720) return 1;
    return 0;
}

static double overfitting_metric(double in_sample, double out_sample) {
    if (in_sample == 0.0) return 0.0;
    return (in_sample - out_sample) / in_sample;
}

int paper_backtest_run(double *in, double *out, size_t n) {
    (void)n;
    return overfitting_metric(*in, *out) > 0.3 ? 1 : 0;
}

static int32_t ema(int32_t p, int32_t a, int32_t b) { return (p * a + b) / (a + 1); }

int paper_dual_ema_backtest(const int32_t *p, int n, int f1, int f2) {
    if (n < 2 || f1 >= f2) return 0;
    int32_t e1 = p[0], e2 = p[0];
    for (int i = 1; i < n; i++) {
        e1 = ema(p[i], f1, e1);
        e2 = ema(p[i], f2, e2);
    }
    return e1 > e2 ? 1 : -1;
}
