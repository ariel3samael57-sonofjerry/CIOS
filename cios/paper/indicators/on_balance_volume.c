#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double value;
    bool valid;
} obv_t;

obv_t obv_update(const obv_t *prev, double price, double volume) {
    obv_t next;
    if (!prev || !prev->valid) {
        next.value = 0.0;
        next.valid = true;
        return next;
    }

    double delta = 0.0;
    if (price > 0.0) {
        if (prev->value > 0.0) {
            if (price > prev->value) {
                delta = volume;
            } else if (price < prev->value) {
                delta = -volume;
            }
        }
    }

    next.value = prev->value + delta;
    next.valid = true;
    return next;
}

bool obv_filter(const obv_t *obv, double threshold) {
    if (!obv || !obv->valid) {
        return false;
    }
    if (threshold <= 0.0) {
        return false;
    }
    if (obv->value > 0.0) {
        return obv->value >= threshold;
    } else {
        return obv->value <= -threshold;
    }
}
