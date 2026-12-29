#include <stdint.h>
#include <stdbool.h>

typedef enum {
    SLIP_NONE = 0,
    SLIP_FIXED_BPS = 1,
    SLIP_DYNAMIC = 2
} slip_variant_t;

typedef struct {
    slip_variant_t variant;
    uint32_t fixed_bps;
    double dynamic_alpha;
} slip_config_t;

static double apply_slip(double price, double size, const slip_config_t *cfg) {
    if (cfg->variant == SLIP_NONE) {
        return price;
    }
    if (cfg->variant == SLIP_FIXED_BPS) {
        return price * (1.0 + (double)cfg->fixed_bps / 10000.0);
    }
    if (cfg->variant == SLIP_DYNAMIC) {
        return price * (1.0 + cfg->dynamic_alpha * size);
    }
    return price;
}

double kraken_backtest_fill_price(double base_price, double order_size, const slip_config_t *cfg) {
    if (!cfg) return base_price;
    return apply_slip(base_price, order_size, cfg);
}

bool kraken_backtest_validate_config(const slip_config_t *cfg) {
    if (!cfg) return false;
    if (cfg->variant == SLIP_FIXED_BPS && cfg->fixed_bps > 10000) return false;
    if (cfg->variant == SLIP_DYNAMIC && cfg->dynamic_alpha < 0.0) return false;
    return true;
}

void kraken_backtest_reset(slip_config_t *cfg) {
    if (!cfg) return;
    cfg->variant = SLIP_NONE;
    cfg->fixed_bps = 0;
    cfg->dynamic_alpha = 0.0;
}
