#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int run_walkforward(const double *prices, int n, int lookback, int horizon) {
    if (n < lookback + horizon) return 0;
    int trades = 0;
    for (int i = lookback; i < n - horizon; i++) {
        double sum = 0.0;
        for (int j = i - lookback; j < i; j++) sum += prices[j];
        double mean = sum / lookback;
        double price = prices[i];
        double next = prices[i + horizon];
        if (price < mean && next > price) trades++;
        else if (price > mean && next < price) trades++;
    }
    return trades;
}

int main(void) {
    double prices[] = {10.0, 9.0, 8.0, 9.5, 10.5, 11.0, 10.0, 9.0, 8.5, 9.5, 10.5, 11.5, 10.5, 9.5, 8.5, 9.5};
    int n = sizeof(prices) / sizeof(prices[0]);
    int lookback = 3;
    int horizon = 1;
    int expected = 4;
    int actual = run_walkforward(prices, n, lookback, horizon);
    if (actual != expected) {
        fprintf(stderr, "FAIL: expected %d trades, got %d\n", expected, actual);
        return 1;
    }
    if (run_walkforward(prices, 5, 3, 1) != 0) {
        fprintf(stderr, "FAIL: insufficient data should yield 0 trades\n");
        return 1;
    }
    if (run_walkforward(NULL, 10, 3, 1) != 0) {
        fprintf(stderr, "FAIL: null pointer should yield 0 trades\n");
        return 1;
    }
    printf("PASS: walkforward mean-reversion tests\n");
    return 0;
}
