/* SPDX-License-Identifier: MIT */
/* Auto-grading scoreboard for Forex sleeves.
 * Freestanding C11 implementation, no libc dependencies.
 * Computes per‑sleeve trade count, expectancy, profit factor (PF),
 * stop‑rule countdown (default 50 trades), and flags sleeves for parking
 * when the stop rule is triggered.
 */

#include <stddef.h>
#include <stdint.h>

/* Trade record supplied by the grading pipeline. */
typedef struct {
    int32_t sleeve_id;   /* Identifier of the sleeve */
    double  profit;      /* Positive for profit, negative for loss */
    double  expectancy;  /* Expected profit per trade (may be zero) */
    double  pf;          /* Profit factor for the trade (optional) */
    int32_t corrected_spread; /* Non‑zero indicates corrected spread usage */
} trade_t;

/* Aggregated statistics for a single sleeve. */
typedef struct {
    int32_t sleeve_id;
    uint32_t trade_count;
    double  total_profit;
    double  total_loss;          /* Absolute value of negative profits */
    double  expectancy;          /* Average profit per trade */
    double  pf;                  /* Profit factor = profit / loss */
    int32_t stop_rule_countdown; /* Trades remaining before stop rule */
    uint8_t flag_parking;        /* 1 if stop rule triggered */
} sleeve_score_t;

/* Maximum number of distinct sleeves supported by the freestanding build.
 * Adjust as needed; the value is deliberately small to stay within static limits.
 */
#define MAX_SLEEVES 128

/* Helper: locate or create a sleeve entry in the output array.
 * Returns pointer to the entry, or NULL if capacity exceeded.
 */
static sleeve_score_t *find_or_create(sleeve_score_t *out, size_t *len, int32_t sleeve_id)
{
    for (size_t i = 0; i < *len; ++i) {
        if (out[i].sleeve_id == sleeve_id) {
            return &out[i];
        }
    }
    if (*len >= MAX_SLEEVES) {
        return NULL;
    }
    sleeve_score_t *e = &out[*len];
    e->sleeve_id = sleeve_id;
    e->trade_count = 0;
    e->total_profit = 0.0;
    e->total_loss = 0.0;
    e->expectancy = 0.0;
    e->pf = 0.0;
    e->stop_rule_countdown = 50; /* default stop‑rule threshold */
    e->flag_parking = 0;
    (*len)++;
    return e;
}

/* Public API: compute scoreboard from an array of graded trades.
 *   trades   – pointer to trade records
 *   n        – number of trade records
 *   out      – caller‑provided buffer for sleeve scores (size >= MAX_SLEEVES)
 *   out_len  – on entry, capacity of out; on exit, number of filled entries
 *
 * The function never allocates memory and never calls external services.
 */
void compute_scoreboard(const trade_t *trades, size_t n
