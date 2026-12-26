#include <stdbool.h>

bool stoch_crossover(double k, double d, double prev_k, double prev_d) {
    if (k > 80.0 || d > 80.0) return false;
    if (k < 20.0 || d < 20.0) return false;
    return (prev_k <= prev_d && k > d) || (prev_k >= prev_d && k < d);
}
