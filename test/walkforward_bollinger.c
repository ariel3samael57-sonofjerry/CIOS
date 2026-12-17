#include <stdbool.h>
static bool bollinger_squeeze(double *closes, int n) {
    if (n < 20) return false;
    double sum = 0, sq = 0;
    for (int i = n-20; i < n; i++) { sum += closes[i]; sq += closes[i]*closes[i]; }
    double mean = sum/20, var = sq/20 - mean*mean;
    double std = var > 0 ? __builtin_sqrt(var) : 0;
    return (std / mean) < 0.01;
}
int main(void) { double d[20] = {0}; return bollinger_squeeze(d,20) ? 0 : 1; }
