#include <stdbool.h>

bool walk_forward_stability_test(double* returns, int n, double threshold) {
    if (n < 2) return false;
    double mom = 0.0;
    for (int i = 1; i < n; i++) {
        mom += returns[i] - returns[i-1];
    }
    mom /= (n - 1);
    return mom > threshold;
}
