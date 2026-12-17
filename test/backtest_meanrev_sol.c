#include "cios.h"

static int walkforward_meanrev_sol(void) {
    double prices[256];
    double z[256];
    int n = load_paper_prices("SOL/USDT", prices, 256);
    if (n < 50) return -1;
    double mean = 0, std = 0;
    for (int i = 0; i < n; i++) {
        mean += prices[i];
    }
    mean /= n;
    for (int i = 0; i < n; i++) {
        double d = prices[i] - mean;
        std += d * d;
    }
    std = sqrt(std / n);
    for (int i = 0; i < n; i++) z[i] = (prices[i] - mean) / std;
    return (z[n-1] < -1.5) ? 1 : 0; /* z-score entry */
}
