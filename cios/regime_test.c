#include <stdio.h>
#include <math.h>

int regime_detect(const double *prices, int n) {
    if (n < 2) return 0;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += prices[i];
    double mean = sum / n;
    double var = 0.0;
    for (int i = 0; i < n; i++) {
        double d = prices[i] - mean;
        var += d * d;
    }
    double std = sqrt(var / n);
    double ret = (prices[n-1] - prices[0]) / prices[0];
    if (std > 0.05 && fabs(ret) > 0.02) return 1;
    return 0;
}

int main(void) {
    double calm[] = {100.0, 100.1, 99.9, 100.0, 100.2};
    double vol[] = {100.0, 95.0, 105.0, 90.0, 110.0, 85.0};
    
    int r1 = regime_detect(calm, 5);
    int r2 = regime_detect(vol, 6);
    
    if (r1 != 0) {
        printf("FAIL: calm detected as volatile\n");
        return 1;
    }
    if (r2 != 1) {
        printf("FAIL: volatile not detected\n");
        return 1;
    }
    printf("PASS\n");
    return 0;
}
