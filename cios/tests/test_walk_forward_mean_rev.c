#include <stdio.h>
#include <stdlib.h>
#include <math.h>

static double mean_reversion_signal(const double *prices, int n, int lookback, double theta) {
    if (n < lookback) return 0.0;
    double mean = 0.0;
    for (int i = n - lookback; i < n; i++) {
        mean += prices[i];
    }
    mean /= lookback;
    return theta * (mean - prices[n - 1]);
}

static double walk_forward_sharpe(const double *prices, int n, int lookback, double theta, int train_size) {
    if (n <= train_size) return -1.0;
    double rets[1024];
    int ret_count = 0;
    for (int i = train_size; i < n; i++) {
        double sig = mean_reversion_signal(prices, i, lookback, theta);
        double ret = prices[i] - prices[i - 1];
        rets[ret_count++] = sig * ret;
    }
    if (ret_count < 2) return -1.0;
    double mean = 0.0;
    for (int i = 0; i < ret_count; i++) mean += rets[i];
    mean /= ret_count;
    double var = 0.0;
    for (int i = 0; i < ret_count; i++) {
        double d = rets[i] - mean;
        var += d * d;
    }
    var /= (ret_count - 1);
    double std = sqrt(var);
    if (std < 1e-9) return 0.0;
    return mean / std;
}

int main(void) {
    double prices[100];
    for (int i = 0; i < 100; i++) {
        prices[i] = 100.0 + 5.0 * sin(i * 0.1);
    }
    
    double sharpe_good = walk_forward_sharpe(prices, 100, 10, 0.5, 50);
    double sharpe_bad = walk_forward_sharpe(prices, 100, 10, 0.0, 50);
    
    if (sharpe_good <= sharpe_bad) {
        fprintf(stderr, "FAIL: good params should outperform bad params\n");
        return 1;
    }
    
    if (sharpe_good < 0.0) {
        fprintf(stderr, "FAIL: expected positive sharpe for mean reversion\n");
        return 1;
    }
    
    double sharpe_invalid = walk_forward_sharpe(prices, 10, 10, 0.5, 50);
    if (sharpe_invalid != -1.0) {
        fprintf(stderr, "FAIL: expected -1.0 for insufficient data\n");
        return 1;
    }
    
    printf("PASS\n");
    return 0;
}
