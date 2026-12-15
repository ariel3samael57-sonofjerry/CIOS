#include <stdint.h>

float cios_rsi_filter(float rsi) {
    if (rsi > 70.0f) return -1.0f;
    if (rsi < 30.0f) return 1.0f;
    return 0.0f;
}
