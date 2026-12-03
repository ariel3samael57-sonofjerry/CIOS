#include <stdint.h>

typedef struct {
    float k;
    float d;
} OscState;

void osc_init(OscState *s) {
    s->k = 0.0f;
    s->d = 0.0f;
}

void osc_update(OscState *s, float price, float low, float high, int period) {
    if (period <= 0) return;
    float range = high - low;
    if (range <= 0.0f) {
        s->k = 50.0f;
    } else {
        float raw = (price - low) / range * 100.0f;
        s->k = s->k + (raw - s->k) / (float)period;
    }
    s->d = s->d + (s->k - s->d) / 3.0f;
}

float osc_k(const OscState *s) {
    return s->k;
}

float osc_d(const OscState *s) {
    return s->d;
}

float osc_fitness(const OscState *s) {
    float diff = s->k - s->d;
    if (diff < 0.0f) diff = -diff;
    return diff;
}
