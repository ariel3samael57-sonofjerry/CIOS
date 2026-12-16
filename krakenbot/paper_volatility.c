#include <math.h>

double realized_volatility(const double *log_returns, int n) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        sum += log_returns[i] * log_returns[i];
    }
    return sqrt(sum / n);
}
