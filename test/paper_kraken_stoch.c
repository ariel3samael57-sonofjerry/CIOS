#include <stdint.h>
int stoch_crossover(double k, double d) {
    static double prev_k = 0, prev_d = 0;
    int sig = (prev_k <= prev_d && k > d) ? 1 : (prev_k >= prev_d && k < d) ? -1 : 0;
    prev_k = k; prev_d = d;
    return sig;
}
