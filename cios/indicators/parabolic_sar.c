#include <math.h>
#include <stdint.h>

typedef struct {
    double sar;
    double ep;
    double af;
    int trend;
} ParabolicSARState;

void parabolic_sar_init(ParabolicSARState *s, double initial_sar, int initial_trend) {
    s->sar = initial_sar;
    s->ep = initial_sar;
    s->af = 0.02;
    s->trend = initial_trend;
}

double parabolic_sar_update(ParabolicSARState *s, double high, double low) {
    if (s->trend > 0) {
        if (high > s->ep) {
            s->ep = high;
            s->af = fmin(s->af + 0.02, 0.20);
        }
        s->sar += s->af * (s->ep - s->sar);
        if (low < s->sar) {
            s->trend = -1;
            s->sar = s->ep;
            s->ep = low;
            s->af = 0.02;
        }
    } else {
        if (low < s->ep) {
            s->ep = low;
            s->af = fmin(s->af + 0.02, 0.20);
        }
        s->sar += s->af * (s->ep - s->sar);
        if (high > s->sar) {
            s->trend = 1;
            s->sar = s->ep;
            s->ep = high;
            s->af = 0.02;
        }
    }
    return s->sar;
}
