#include "paper_kraken_kelly.h"
#include <stdint.h>
#include <stddef.h>

#define KELLY_MAX_FRACTION_NUM 1
#define KELLY_MAX_FRACTION_DEN 4
#define KELLY_MIN_EDGE_BPS 10

int32_t kelly_calculate_position_bps(const kelly_params_t *params, int64_t equity_usd_cents)
{
    if (!params || equity_usd_cents <= 0) {
        return 0;
    }

    if (params->win_prob_bps <= 0 || params->win_prob_bps >= 10000) {
        return 0;
    }

    if (params->avg_win_bps <= 0 || params->avg_loss_bps <= 0) {
        return 0;
    }

    int64_t win_prob = params->win_prob_bps;
    int64_t lose_prob = 10000 - win_prob;
    int64_t avg_win = params->avg_win_bps;
    int64_t avg_loss = params->avg_loss_bps;

    int64_t expected_return_bps = (win_prob * avg_win - lose_prob * avg_loss) / 10000;

    if (expected_return_bps <= KELLY_MIN_EDGE_BPS) {
        return 0;
    }

    int64_t variance_bps = (win_prob * avg_win * avg_win + lose_prob * avg_loss * avg_loss) / 10000;
    if (variance_bps <= 0) {
        return 0;
    }

    int64_t kelly_fraction_bps = (expected_return_bps * 10000) / variance_bps;

    int64_t max_fraction_bps = (10000 * KELLY_MAX_FRACTION_NUM) / KELLY_MAX_FRACTION_DEN;
    if (kelly_fraction_bps > max_fraction_bps) {
        kelly_fraction_bps = max_fraction_bps;
    }

    int64_t position_cents = (equity_usd_cents * kelly_fraction_bps) / 10000;
    int32_t position_bps = (int32_t)((position_cents * 10000) / equity_usd_cents);

    if (position_bps < 0) position_bps = 0;
    if (position_bps > max_fraction_bps) position_bps = (int32_t)max_fraction_bps;

    return position_bps;
}

int kelly_validate_params(const kelly_params_t *params)
{
    if (!params) return -1;
    if (params->win_prob_bps <= 0 || params->win_prob_bps >= 10000) return -2;
    if (params->avg_win_bps <= 0) return -3;
    if (params->avg_loss_bps <= 0) return -4;
    if (params->lookback_trades < 10) return -5;
    return 0;
}
