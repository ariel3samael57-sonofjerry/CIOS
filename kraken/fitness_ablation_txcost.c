/* Paper Kraken: Fitness ablation for transaction cost assumptions */
/* Freestanding C11, no libc */

#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t maker_fee_bps;
    uint64_t taker_fee_bps;
    uint64_t slippage_bps;
    uint64_t latency_ms;
} txcost_model_t;

typedef struct {
    uint64_t pnl_bps;
    uint64_t trades;
    uint64_t volume_bps;
} fitness_result_t;

static inline uint64_t mul_div_u64(uint64_t a, uint64_t b, uint64_t c)
{
    __uint128_t prod = (__uint128_t)a * b;
    return (uint64_t)(prod / c);
}

fitness_result_t fitness_ablation_run(const txcost_model_t *model,
                                      const uint64_t *price_series,
                                      size_t n_prices,
                                      uint64_t initial_capital_bps)
{
    fitness_result_t res = {0};
    uint64_t capital = initial_capital_bps;
    uint64_t position = 0;
    uint64_t entry_price = 0;

    for (size_t i = 1; i < n_prices; i++) {
        uint64_t prev = price_series[i - 1];
        uint64_t curr = price_series[i];
        int64_t diff = (int64_t)curr - (int64_t)prev;

        if (diff > 0 && position == 0) {
            uint64_t cost = mul_div_u64(curr, model->taker_fee_bps + model->slippage_bps, 10000);
            if (capital >= cost) {
                position = capital - cost;
                entry_price = curr;
                capital = 0;
                res.trades++;
            }
        } else if (diff < 0 && position > 0) {
            uint64_t gross = mul_div_u64(position, curr, entry_price);
            uint64_t cost = mul_div_u64(gross, model->taker_fee_bps + model->slippage_bps, 10000);
            capital = (gross > cost) ? gross - cost : 0;
            position = 0;
            res.trades++;
        }
    }

    if (position > 0) {
        uint64_t last = price_series[n_prices - 1];
        uint64_t gross = mul_div_u64(position, last, entry_price);
        uint64_t cost = mul_div_u64(gross, model->maker_fee_bps, 10000);
        capital = (gross > cost) ? gross - cost : 0;
    }

    if (initial_capital_bps > 0) {
        res.pnl_bps = mul_div_u64(capital, 10000, initial_capital_bps);
        res.volume_bps = mul_div_u64(res.trades * 10000, 1, n_prices > 0 ? n_prices : 1);
    }
    return res;
}
