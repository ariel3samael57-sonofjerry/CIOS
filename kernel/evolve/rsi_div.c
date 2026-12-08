#include <stdbool.h>
bool rsi_divergence(double *price, double *rsi, int n) {
    if (n < 3) return false;
    return (price[n-1] > price[n-2] && rsi[n-1] < rsi[n-2]) ||
           (price[n-1] < price[n-2] && rsi[n-1] > rsi[n-2]);
}
