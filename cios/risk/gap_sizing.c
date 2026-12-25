#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double max_position_usd;
    double gap_threshold;
} RiskConfig;

typedef struct {
    double price_before;
    double price_after;
} GapEvent;

double compute_position_size(const RiskConfig *cfg, const GapEvent *gap) {
    if (!cfg || !gap) return 0.0;
    if (cfg->max_position_usd <= 0.0) return 0.0;
    if (gap->price_before <= 0.0) return 0.0;

    double gap_pct = (gap->price_after - gap->price_before) / gap->price_before;
    double abs_gap = gap_pct < 0.0 ? -gap_pct : gap_pct;

    if (abs_gap > cfg->gap_threshold) {
        return 0.0;
    }

    double scale = 1.0 - (abs_gap / cfg->gap_threshold);
    if (scale < 0.0) scale = 0.0;
    if (scale > 1.0) scale = 1.0;

    return cfg->max_position_usd * scale;
}

bool validate_gap_sizing(const RiskConfig *cfg, const GapEvent *gap, double expected_size) {
    double actual = compute_position_size(cfg, gap);
    double diff = actual - expected_size;
    if (diff < 0.0) diff = -diff;
    return diff < 1e-9;
}

int main(void) {
    RiskConfig cfg = {10000.0, 0.05};
    GapEvent gap = {100.0, 104.0};
    double size = compute_position_size(&cfg, &gap);
    if (size < 2000.0 || size > 2000.1) return 1;
    gap.price_after = 110.0;
    size = compute_position_size(&cfg, &gap);
    if (size != 0.0) return 1;
    return 0;
}
