#include <stdint.h>

static inline float vw_rsi(const float *price, const float *vol, int len, int period) {
    if (len < period + 1) return 50.0f;
    float up = 0.0f, down = 0.0f, v_up = 0.0f, v_down = 0.0f;
    for (int i = 1; i <= period; i++) {
        float ch = price[i] - price[i-1];
        float v = vol[i];
        if (ch > 0) { up += ch * v; v_up += v; } else { down -= ch * v; v_down += v; }
    }
    float rs = (v_down > 0.0f) ? (up / v_up) / (down / v_down) : 100.0f;
    return 100.0f - (100.0f / (1.0f + rs));
}
