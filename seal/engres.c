#include <stdint.h>
int64_t engres_anomaly_detect(const int64_t *series, size_t n) {
    if (!series || n < 3) return 0;
    int64_t sum = 0, sq = 0;
    for (size_t i = 0; i < n; i++) { sum += series[i]; sq += series[i]*series[i]; }
    int64_t mean = sum / (int64_t)n;
    int64_t var = (sq / (int64_t)n) - mean*mean;
    return var > (mean/10) ? 1 : 0;
}
#include "cios.h"

int engres_calc(int a, int b, char op) {
    if (op == '+') return a + b;
    if (op == '-') return a - b;
    if (op == '*') return a * b;
    if (op == '/') return b ? a / b : 0;
    return 0;
}

int main(void) {
    return engres_calc(2, 3, '+');
}
