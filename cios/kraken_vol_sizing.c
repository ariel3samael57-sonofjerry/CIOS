#include <stdint.h>
#include <math.h>

typedef struct {
    double base_size;
    double vix;
    double vix_neutral;
    double min_scale;
    double max_scale;
} VolSizingConfig;

static double clamp(double v, double lo, double hi) {
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}

double vol_scaled_size(const VolSizingConfig *cfg) {
    if (!cfg) return 0.0;
    if (cfg->base_size <= 0.0) return 0.0;
    if (cfg->vix <= 0.0) return 0.0;
    if (cfg->vix_neutral <= 0.0) return 0.0;

    double ratio = cfg->vix_neutral / cfg->vix;
    double scale = clamp(ratio, cfg->min_scale, cfg->max_scale);
    double size = cfg->base_size * scale;

    if (size < 0.0) size = 0.0;
    return size;
}

int vol_sizing_is_paper_only(void) {
    return 1;
}

void vol_sizing_assert_paper(const VolSizingConfig *cfg) {
    (void)cfg;
    if (!vol_sizing_is_paper_only()) {
        __builtin_trap();
    }
}

double vol_sizing_test_vector(void) {
    VolSizingConfig cfg = {
        .base_size = 1.0,
        .vix = 20.0,
        .vix_neutral = 20.0,
        .min_scale = 0.1,
        .max_scale = 2.0
    };
    return vol_scaled_size(&cfg);
}
