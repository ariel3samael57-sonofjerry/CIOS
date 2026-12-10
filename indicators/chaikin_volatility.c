#include <stdint.h>

typedef struct {
    double value;
    int valid;
} cv_state_t;

void cv_init(cv_state_t *s) {
    s->value = 0.0;
    s->valid = 0;
}

void cv_update(cv_state_t *s, double high, double low, double close) {
    if (high <= low) {
        s->valid = 0;
        return;
    }
    double range = high - low;
    double mid = (high + low) / 2.0;
    double dist = close - mid;
    s->value = (dist / range) * 100.0;
    s->valid = 1;
}

double cv_get(const cv_state_t *s) {
    return s->valid ? s->value : 0.0;
}
