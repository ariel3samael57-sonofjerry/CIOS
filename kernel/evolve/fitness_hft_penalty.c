/* SPDX-License-Identifier: MIT */
/* Fitness penalty for high-frequency trades in paper evolve */

#include <stdint.h>
#include <stddef.h>

#define HFT_WINDOW_MS     1000
#define HFT_MAX_TRADES    5
#define HFT_PENALTY_BASE  1000

struct trade_record {
    uint64_t timestamp_ms;
    uint32_t symbol_id;
};

static struct trade_record trade_log[256];
static size_t trade_log_len = 0;

void fitness_hft_log_trade(uint64_t now_ms, uint32_t symbol_id)
{
    if (trade_log_len < 256) {
        trade_log[trade_log_len++] = (struct trade_record){now_ms, symbol_id};
    } else {
        for (size_t i = 1; i < 256; i++) {
            trade_log[i - 1] = trade_log[i];
        }
        trade_log[255] = (struct trade_record){now_ms, symbol_id};
    }
}

uint32_t fitness_hft_penalty(uint64_t now_ms, uint32_t base_fitness)
{
    uint32_t recent_count = 0;
    uint64_t window_start = (now_ms > HFT_WINDOW_MS) ? now_ms - HFT_WINDOW_MS : 0;

    for (size_t i = 0; i < trade_log_len; i++) {
        if (trade_log[i].timestamp_ms >= window_start) {
            recent_count++;
        }
    }

    if (recent_count <= HFT_MAX_TRADES) {
        return base_fitness;
    }

    uint32_t excess = recent_count - HFT_MAX_TRADES;
    uint32_t penalty = excess * HFT_PENALTY_BASE;

    return (penalty >= base_fitness) ? 0 : base_fitness - penalty;
}

void fitness_hft_reset(void)
{
    trade_log_len = 0;
}

