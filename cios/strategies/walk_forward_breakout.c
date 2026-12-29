#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef struct {
    double high;
    double low;
    double close;
} CiosBar;

typedef struct {
    int64_t entry_idx;
    double entry_price;
    double stop_price;
    int active;
} CiosPosition;

typedef struct {
    double equity;
    int64_t trades;
    int64_t wins;
} CiosStats;

static void cios_breakout_init(CiosPosition *pos) {
    pos->entry_idx = -1;
    pos->entry_price = 0.0;
    pos->stop_price = 0.0;
    pos->active = 0;
}

static void cios_breakout_step(const CiosBar *bars, size_t n, int64_t i,
                               int lookback, CiosPosition *pos, CiosStats *stats) {
    if (i < lookback) return;

    if (!pos->active) {
        double hh = bars[i - 1].high;
        double ll = bars[i - 1].low;
        for (int64_t j = i - lookback; j < i; ++j) {
            if (bars[j].high > hh) hh = bars[j].high;
            if (bars[j].low < ll) ll = bars[j].low;
        }
        if (bars[i].close > hh) {
            pos->active = 1;
            pos->entry_idx = i;
            pos->entry_price = bars[i].close;
            pos->stop_price = ll;
        }
    } else {
        if (bars[i].low <= pos->stop_price) {
            double pnl = pos->stop_price - pos->entry_price;
            stats->equity += pnl;
            stats->trades++;
            if (pnl > 0.0) stats->wins++;
            cios_breakout_init(pos);
        }
    }
}

static double cios_sharpe(const double *returns, size_t n) {
    if (n < 2) return 0.0;
    double sum = 0.0, sum2 = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum += returns[i];
        sum2 += returns[i] * returns[i];
    }
    double mean = sum / (double)n;
    double var = (sum2 / (double)n) - (mean * mean);
    if (var < 1e-12) return 0.0;
    double std = var > 0.0 ? __builtin_sqrt(var) : 0.0;
    return (mean / std) * 252.0;
}

typedef struct {
    int64_t train_start;
    int64_t train_end;
    int64_t test_start;
    int64_t test_end;
    double sharpe;
    double max_dd;
} CiosFoldResult;

int cios_walk_forward(const CiosBar *bars, size_t n, int lookback,
                      int64_t train_len, int64_t test_len,
                      CiosFoldResult *out, size_t out_cap) {
    if (n < (size_t)(train_len + test_len) || out_cap == 0) return 0;

    size_t folds = 0;
    int64_t start = 0;
    while (start + train_len + test_len <= (int64_t)n && folds < out_cap) {
        int64_t t_end = start + train_len;
        int64_t te_end = t_end + test_len;

        CiosPosition pos;
        cios_breakout_init(&pos);
        CiosStats stats = {1.0, 0, 0};

        double peak = 1.0, max_dd = 0.0;
        double rets[1024];
        size_t ret_n = 0;
        double prev_close = bars[start].close;

        for (int64_t i = start; i < te_end; ++i) {
            cios_breakout_step(bars, n, i, lookback, &pos, &stats);
            if (i >= t_end) {
                double r = (bars[i].close - prev_close) / prev_close;
                if (ret_n < 1024) rets[ret_n++] = r;
                prev_close = bars[i].close;
                double eq = stats.equity;
                if (eq > peak) peak = eq;
                double dd = (peak - eq) / peak;
                if (dd > max_dd) max_dd = dd;
            }
        }

        out[folds].train_start = start;
        out[folds].train_end = t_end;
        out[folds].test_start = t_end;
        out[folds].test_end = te_end;
        out[folds].sharpe = cios_sharpe(rets, ret_n);
        out[folds].max_dd = max_dd;
        folds++;
        start += test_len;
    }
    return (int)folds;
}

int cios_test_walk_forward(void) {
    CiosBar bars[100];
    for (int i = 0; i < 100; ++i) {
        bars[i].high = 100.0 + i * 0.1;
        bars[i].low = 99.0 + i * 0.1;
        bars[i].close = 100.0 + i * 0.1;
    }
    CiosFoldResult res[10];
    int n = cios_walk_forward(bars, 100, 5, 50, 10, res, 10);
    if (n <= 0) return 1;
    if (res[0].train_start != 0) return 1;
    if (res[0].train_end != 50) return 1;
    if (res[0].test_start != 50) return 1;
    if (res[0].test_end != 60) return 1;
    if (res[0].sharpe <= 0.0) return 1;
    return 0;
}

int main(void) {
    return cios_test_walk_forward();
}
