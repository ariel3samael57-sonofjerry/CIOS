#include <stdio.h>
#include <math.h>

static double mean(const double *arr, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += arr[i];
    return s / n;
}

static double stddev(const double *arr, int n, double m) {
    double s = 0.0;
    for (int i = 0; i < n; i++) {
        double d = arr[i] - m;
        s += d * d;
    }
    return sqrt(s / n);
}

int main(void) {
    double prices[] = {100.0, 102.0, 98.0, 101.0, 99.0, 103.0, 97.0, 100.0};
    int n = 8;
    int window = 4;
    double m = mean(prices, n);
    double sd = stddev(prices, n, m);
    int signals = 0;
    double pnl = 0.0;

    for (int i = window; i < n; i++) {
        double wmean = 0.0;
        for (int j = i - window; j < i; j++) wmean += prices[j];
        wmean /= window;
        double z = (prices[i] - wmean) / sd;

        if (z < -1.5) {
            signals++;
            pnl += (prices[i + 1] - prices[i]) / prices[i];
        } else if (z > 1.5) {
            signals++;
            pnl += (prices[i] - prices[i + 1]) / prices[i];
        }
    }

    printf("signals=%d pnl=%.6f\n", signals, pnl);
    if (signals == 0) return 1;
    if (pnl <= 0.0) return 1;
    return 0;
}
