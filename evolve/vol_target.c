#include "evolve.h"

double vol_target_wrap(double (*fit)(void*), void *ctx, double vol) {
    double f = fit(ctx);
    return f * (vol > 0.0 ? 1.0 / vol : 0.0);
}
