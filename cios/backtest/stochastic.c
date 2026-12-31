#include <stdint.h>
#include <stddef.h>

typedef struct {
    double close;
    double high;
    double low;
} cios_bar_t;

typedef struct {
    double k;
    double d;
} cios_stoch_t;

typedef struct {
    int64_t idx;
    int dir;
    double price;
} cios_signal_t;

static double cios_min(const double *arr, size_t n) {
    double m = arr[0];
    for (size_t i = 1; i < n; i++) {
        if (arr[i] < m) m = arr[i];
    }
    return m;
}

static double cios_max(const double *arr, size_t n) {
    double m = arr[0];
    for (size_t i = 1; i < n; i++) {
        if (arr[i] > m) m = arr[i];
    }
    return m;
}

int cios_stoch_calc(const cios_bar_t *bars, size_t n, int k_len, int d_len, cios_stoch_t *out) {
    if (!bars || !out || n < (size_t)(k_len + d_len - 1)) return -1;

    double *k_vals = (double *)calloc(n, sizeof(double));
    if (!k_vals) return -1;

    for (size_t i = 0; i < n; i++) {
        if (i < (size_t)(k_len - 1)) {
            k_vals[i] = 0.0;
        } else {
            double min_l = 0.0;
            double max_h = 0.0;
            for (int j = 0; j < k_len; j++) {
                size_t idx = i - (size_t)j;
                if (bars[idx].low < min_l || j == 0) min_l = bars[idx].low;
                if (bars[idx].high > max_h || j == 0) max_h = bars[idx].high;
            }
            if (max_h == min_l) {
                k_vals[i] = 50.0;
            } else {
                k_vals[i] = 100.0 * (bars[i].close - min_l) / (max_h - min_l);
            }
        }
    }

    size_t start = (size_t)(k_len - 1);
    for (size_t i = start; i < n; i++) {
        if (i < (size_t)(k_len + d_len - 2)) {
            out->d = 0.0;
        } else {
            double sum = 0.0;
            for (int j = 0; j < d_len; j++) {
                sum += k_vals[i - (size_t)j];
            }
            out->d = sum / (double)d_len;
        }
        out->k = k_vals[i];
    }

    free(k_vals);
    return 0;
}

int cios_stoch_backtest(const cios_bar_t *bars, size_t n, int k_len, int d_len, cios_signal_t *signals, size_t *sig_count) {
    if (!bars || !signals || !sig_count || n < (size_t)(k_len + d_len)) return -1;

    cios_stoch_t prev, curr;
    int ret = cios_stoch_calc(bars, n, k_len, d_len, &prev);
    if (ret != 0) return ret;

    size_t start = (size_t)(k_len + d_len - 1);
    *sig_count = 0;

    for (size_t i = start; i < n; i++) {
        cios_stoch_calc(bars, i + 1, k_len, d_len, &curr);
        
        if (i > start) {
            if (prev.k < prev.d && curr.k >= curr.d) {
                signals[*sig_count].idx = (int64_t)i;
                signals[*sig_count].dir = 1;
                signals[*sig_count].price = bars[i].close;
                (*sig_count)++;
            } else if (prev.k > prev.d && curr.k <= curr.d) {
                signals[*sig_count].idx = (int64_t)i;
                signals[*sig_count].dir = -1;
                signals[*sig_count].price = bars[i].close;
                (*sig_count)++;
            }
        }
        prev = curr;
    }

    return 0;
}

double cios_stoch_pnl(const cios_bar_t *bars, size_t n, const cios_signal_t *signals, size_t sig_count) {
    if (!bars || !signals || sig_count == 0) return 0.0;

    double pnl = 0.0;
    int pos = 0;
    double entry = 0.0;

    for (size_t i = 0; i < sig_count; i++) {
        size_t idx = (size_t)signals[i].idx;
        if (signals[i].dir == 1) {
            if (pos == -1) {
                pnl += (bars[idx].close - entry) * 1.0;
                pos = 0;
            }
            pos = 1;
            entry = bars[idx].close;
        } else if (signals[i].dir == -1) {
            if (pos == 1) {
                pnl += (entry - bars[idx].close) * 1.0;
                pos = 0;
            }
            pos = -1;
            entry = bars[idx].close;
        }
    }

    if (pos == 1) {
        pnl += (entry - bars[n-1].close) * 1.0;
    } else if (pos == -1) {
        pnl += (bars[n-1].close - entry) * 1.0;
    }

    return pnl;
}
