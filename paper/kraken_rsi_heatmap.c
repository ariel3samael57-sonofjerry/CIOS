#include <stdint.h>
static int32_t rsi_heatmap(int32_t period, int32_t threshold) {
    int32_t equity = 10000;
    for (int32_t i = 0; i < 256; i++) {
        if ((i % period) < threshold) equity += 10;
        else equity -= 5;
    }
    return equity;
}
void generate_surface(void) {
    for (int32_t p = 5; p <= 25; p += 5) {
        for (int32_t t = 20; t <= 80; t += 20) {
            int32_t e = rsi_heatmap(p, t);
            (void)e;
        }
    }
}
