#include <stdbool.h>
bool stoch_rsi_cross(const float k[], const float d[], int n) {
    if (n < 2) return false;
    return (k[n-2] <= d[n-2] && k[n-1] > d[n-1]);
}
