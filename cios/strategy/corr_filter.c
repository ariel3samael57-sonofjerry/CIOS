#include <stdint.h>
#include <math.h>

typedef struct {
    double btc;
    double eth;
} PricePair;

int corr_filter_select(const PricePair *pairs, size_t n, int *selected) {
    if (!pairs || n < 2 || !selected) return -1;

    double sum_btc = 0.0, sum_eth = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum_btc += pairs[i].btc;
        sum_eth += pairs[i].eth;
    }
    double mean_btc = sum_btc / (double)n;
    double mean_eth = sum_eth / (double)n;

    double cov = 0.0, var_btc = 0.0, var_eth = 0.0;
    for (size_t i = 0; i < n; i++) {
        double db = pairs[i].btc - mean_btc;
        double de = pairs[i].eth - mean_eth;
        cov += db * de;
        var_btc += db * db;
        var_eth += de * de;
    }

    if (var_btc < 1e-12 || var_eth < 1e-12) return -1;

    double corr = cov / sqrt(var_btc * var_eth);

    if (corr > 0.85) {
        *selected = 0;
        return 0;
    } else if (corr < -0.85) {
        *selected = 1;
        return 0;
    } else {
        *selected = -1;
        return 0;
    }
}
