#include <stdint.h>

typedef struct {
    float af;
    float ep;
    float sar;
    int trend_up;
    int initialized;
} SarState;

void sar_init(SarState *s, float initial_af) {
    s->af = initial_af;
    s->ep = 0.0f;
    s->sar = 0.0f;
    s->trend_up = 1;
    s->initialized = 0;
}

float sar_update(SarState *s, float high, float low) {
    if (!s->initialized) {
        s->sar = s->trend_up ? low : high;
        s->ep = s->trend_up ? high : low;
        s->initialized = 1;
        return s->sar;
    }

    s->sar += s->af * (s->ep - s->sar);

    if (s->trend_up) {
        if (s->sar > low) {
            s->trend_up = 0;
            s->sar = s->ep;
            s->ep = low;
            s->af = 0.02f;
        } else {
            if (high > s->ep) {
                s->ep = high;
                s->af += 0.02f;
                if (s->af > 0.2f) s->af = 0.2f;
            }
        }
    } else {
        if (s->sar < high) {
            s->trend_up = 1;
            s->sar = s->ep;
            s->ep = high;
            s->af = 0.02f;
        } else {
            if (low < s->ep) {
                s->ep = low;
                s->af += 0.02f;
                if (s->af > 0.2f) s->af = 0.2f;
            }
        }
    }

    return s->sar;
}
