#include <stdbool.h>

bool stoch_crossover(double k, double d, double prev_k, double prev_d) {
    if (prev_k <= prev_d && k > d) return true;
    if (prev_k >= prev_d && k < d) return true;
    return false;
}
