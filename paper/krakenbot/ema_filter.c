#include <stdbool.h>
#include <stdint.h>

typedef struct {
    double ema_15m;
    double ema_1h;
    double ema_4h;
    double alpha_15m;
    double alpha_1h;
    double alpha_4h;
    bool initialized;
} EmaFilter;

static double ema_alpha(int period) {
    return 2.0 / (period + 1.0);
}

void ema_filter_init(EmaFilter *f) {
    f->ema_15m = 0.0;
    f->ema_1h = 0.0;
    f->ema_4h = 0.0;
    f->alpha_15m = ema_alpha(20);
    f->alpha_1h = ema_alpha(20);
    f->alpha_4h = ema_alpha(20);
    f->initialized = false;
}

void ema_filter_update(EmaFilter *f, double price_15m, double price_1h, double price_4h) {
    if (!f->initialized) {
        f->ema_15m = price_15m;
        f->ema_1h = price_1h;
        f->ema_4h = price_4h;
        f->initialized = true;
    } else {
        f->ema_15m = f->alpha_15m * price_15m + (1.0 - f->alpha_15m) * f->ema_15m;
        f->ema_1h = f->alpha_1h * price_1h + (1.0 - f->alpha_1h) * f->ema_1h;
        f->ema_4h = f->alpha_4h * price_4h + (1.0 - f->alpha_4h) * f->ema_4h;
    }
}

bool ema_filter_aligned_bullish(const EmaFilter *f) {
    if (!f->initialized) return false;
    return f->ema_15m > f->ema_1h && f->ema_1h > f->ema_4h;
}

bool ema_filter_aligned_bearish(const EmaFilter *f) {
    if (!f->initialized) return false;
    return f->ema_15m < f->ema_1h && f->ema_1h < f->ema_4h;
}
