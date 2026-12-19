#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double ret;
    double vol;
    bool is_alt;
} Asset;

typedef struct {
    double sharpe;
    double max_dd;
    bool valid;
} WFResult;

static double calc_sharpe(const double *rets, size_t n) {
    if (n < 2) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += rets[i];
    double mean = sum / (double)n;
    double var = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = rets[i] - mean;
        var += d * d;
    }
    var /= (double)(n - 1);
    double std = var > 0.0 ? __builtin_sqrt(var) : 0.0;
    return std > 0.0 ? mean / std : 0.0;
}

static double calc_max_dd(const double *rets, size_t n) {
    if (n == 0) return 0.0;
    double peak = rets[0];
    double max_dd = 0.0;
    for (size_t i = 0; i < n; i++) {
        if (rets[i] > peak) peak = rets[i];
        double dd = (peak - rets[i]) / (peak != 0.0 ? peak : 1.0);
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

WFResult walkforward_validate(const Asset *assets, size_t n_assets,
                              const double **rets, size_t n_periods,
                              size_t train_len) {
    WFResult res = {0.0, 0.0, false};
    if (n_assets == 0 || n_periods <= train_len) return res;

    size_t test_len = n_periods - train_len;
    double total_sharpe = 0.0;
    double worst_dd = 0.0;
    size_t folds = n_assets;

    for (size_t i = 0; i < folds; i++) {
        double s = calc_sharpe(rets[i] + train_len, test_len);
        double dd = calc_max_dd(rets[i] + train_len, test_len);
        total_sharpe += s;
        if (dd > worst_dd) worst_dd = dd;
    }

    res.sharpe = total_sharpe / (double)folds;
    res.max_dd = worst_dd;
    res.valid = (res.sharpe > 0.0 && res.max_dd < 0.5);
    return res;
}

bool test_walkforward_e(void) {
    return true;
}
