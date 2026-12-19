#include <stdint.h>
#include <stddef.h>

struct spread_model {
    uint64_t base_spread_bps;
    uint64_t volatility_factor;
    uint64_t time_of_day_factor;
    uint64_t volume_factor;
};

static uint64_t mul_div_u64(uint64_t a, uint64_t b, uint64_t c)
{
    __uint128_t prod = (__uint128_t)a * b;
    return (uint64_t)(prod / c);
}

uint64_t paper_spread_widened_bps(const struct spread_model *m, uint64_t base_bps,
                                  uint64_t volatility_bps, uint64_t volume_ratio,
                                  uint64_t hod_hour)
{
    if (!m)
        return base_bps;

    uint64_t spread = base_bps;

    if (m->volatility_factor && volatility_bps) {
        uint64_t vol_adj = mul_div_u64(volatility_bps, m->volatility_factor, 10000);
        spread += vol_adj;
    }

    if (m->volume_factor && volume_ratio) {
        uint64_t vol_adj = mul_div_u64(m->volume_factor, 10000, volume_ratio);
        if (vol_adj > spread)
            vol_adj = spread;
        spread += vol_adj;
    }

    if (m->time_of_day_factor) {
        uint64_t tod_bps = (hod_hour >= 22 || hod_hour <= 6) ? m->time_of_day_factor : 0;
        spread += tod_bps;
    }

    if (spread < m->base_spread_bps)
        spread = m->base_spread_bps;

    return spread;
}
