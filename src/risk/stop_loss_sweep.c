#include <stdio.h>
static void sweep_stop_loss(double prices[], int n, double distances[], int m) {
    for (int i = 0; i < m; i++) {
        double sl = distances[i];
        double pnl = 0.0;
        for (int j = 1; j < n; j++) {
            if (prices[j] < prices[j-1] * (1.0 - sl)) { pnl -= sl; break; }
        }
        printf("%f %f\n", sl, pnl);
    }
}
