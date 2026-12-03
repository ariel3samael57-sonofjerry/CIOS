#include <stdio.h>
#include <stdlib.h>

double ema(double price, double alpha, double previous_ema) {
    return alpha * price + (1 - alpha) * previous_ema;
}

void apply_ema_filter(double *prices, int length, double alpha) {
    if (length < 2) {
        fprintf(stderr, "Not enough data for EMA filter\n");
        return;
    }

    double previous_ema = prices[0];
    for (int i = 1; i < length; i++) {
        prices[i] = ema(prices[i], alpha, previous_ema);
        previous_ema = prices[i];
    }
}

int main() {
    double prices[] = {100.0, 102.0, 101.0, 103.0};
    int length = sizeof(prices) / sizeof(prices[0]);
    double alpha = 0.2;
    apply_ema_filter(prices, length, alpha);
    for (int i = 0; i < length; i++) {
        printf("%f\n", prices[i]);
    }
    return 0;
}
