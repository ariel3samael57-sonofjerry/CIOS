#include <stddef.h>
#include <stdint.h>

void paper_strategy_heatmap(uint8_t *out, size_t n, const int32_t *vals, size_t vlen) {
    if (!out || !vals || n < vlen) return;
    for (size_t i = 0; i < vlen && i < n; i++) {
        uint8_t v = (uint8_t)((vals[i] > 0 ? vals[i] : -vals[i]) % 256);
        out[i] = v;
    }
}
