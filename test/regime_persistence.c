#include <stdbool.h>

bool regime_persist_walkforward(const int *regimes, int n, int window) {
    if (n < window) return false;
    for (int i = window; i < n; ++i) {
        if (regimes[i] != regimes[i-1]) return false;
    }
    return true;
}
