#include <stdint.h>

int ma_crossover_paper(double *prices, int n, int fast, int slow, int *signal) {
    if (n < slow || fast >= slow) return 0;
    double sumf = 0, sums = 0;
    for (int i = 0; i < slow; i++) {
        if (i >= n - fast) sumf += prices[i];
        sums += prices[i];
    }
    double maf = sumf / fast;
    double mas = sums / slow;
    *signal = (maf > mas) ? 1 : (maf < mas) ? -1 : 0;
    return 1;
}
