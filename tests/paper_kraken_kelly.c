#include <stdint.h>

static float kelly_fraction(float p, float b) {
    if (p <= 0.0f || b <= 0.0f) return 0.0f;
    return p - (1.0f - p) / b;
}

int main(void) {
    float win_rates[5] = {0.4f, 0.5f, 0.6f, 0.7f, 0.8f};
    float b = 1.0f;
    for (int i = 0; i < 5; i++) {
        float f = kelly_fraction(win_rates[i], b);
        if (f < 0.0f || f > 1.0f) return 1;
    }
    return 0;
}
