#include <stdint.h>

int32_t momentum_backtest(void) {
    int32_t scores[10] = {0};
    for (int i = 0; i < 10; i++) scores[i] = i * 2;
    int32_t sum = 0;
    for (int i = 0; i < 10; i++) sum += scores[i];
    return sum / 10;
}
#include <stdint.h>

int walkforward_dual_momentum(const double *prices, int n, int tf1, int tf2) {
    if (n < tf2 + 2) return 0;
    double mom1 = prices[n-1] - prices[n-1-tf1];
    double mom2 = prices[n-1] - prices[n-1-tf2];
    return (mom1 > 0 && mom2 > 0) ? 1 : 0;
}

int main(void) {
    double p[] = {10,11,12,13,14,15,16,17,18,19,20};
    return walkforward_dual_momentum(p, 11, 3, 5);
}
