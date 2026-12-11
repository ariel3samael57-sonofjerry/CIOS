#include <stdint.h>

static double v_w_rsi(const double *closes, const double *vols, size_t n, size_t period) {
    if (n < period + 1) return 50.0;
    double up = 0.0, down = 0.0, v_up = 0.0, v_down = 0.0;
    for (size_t i = 1; i <= period; ++i) {
        double ch = closes[i] - closes[i-1];
        double v = vols[i];
        if (ch > 0) { up += ch * v; v_up += v; } else { down += -ch * v; v_down += v; }
    }
    double rs = (v_down > 0.0) ? (up / v_up) / (down / v_down) : 100.0;
    return 100.0 - (100.0 / (1.0 + rs));
}
