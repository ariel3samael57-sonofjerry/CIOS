#include <stdint.h>

static float stoch_rsi(const float *rsi, int n, int k, int d) {
    float minv = rsi[0], maxv = rsi[0];
    for (int i = 1; i < n; i++) {
        if (rsi[i] < minv) minv = rsi[i];
        if (rsi[i] > maxv) maxv = rsi[i];
    }
    return (maxv - minv) > 0.0f ? (rsi[n-1] - minv) / (maxv - minv) : 0.0f;
}

int main(void) { return 0; }
