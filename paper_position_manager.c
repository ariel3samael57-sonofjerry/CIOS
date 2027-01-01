/* paper_position_manager.c
 *
 * Implements a simple partial‑exit ladder for paper‑only positions.
 * The ladder breaks a requested exit amount into a series of
 * decreasing power‑of‑two steps. This deterministic scheme is useful
 * for unit‑tests that verify the exact sequence of partial exits.
 *
 * The API is deliberately minimal: callers provide a buffer for the
 * step sizes and the function returns the number of steps written.
 *
 * No external dependencies, suitable for the freestanding C11 kernel.
 */

#include <stddef.h>
#include <stdint.h>

/* Compute the highest power of two that does not exceed `value`.
 * Returns 0 if value is 0. */
static uint64_t highest_pow2(uint64_t value)
{
    if (value == 0) return 0;
    /* Fill all bits below the highest set bit, then add 1 and shift right. */
    value |= value >> 1;
    value |= value >> 2;
    value |= value >> 4;
    value |= value >> 8;
    value |= value >> 16;
    value |= value >> 32;
    return (value + 1) >> 1;
}

/* partial_exit_ladder
 *
 * Parameters
 *   total        – total position size (unused in this simple model)
 *   exit_amount  – amount the caller wishes to exit partially
 *   out_steps    – buffer to receive the ladder steps (must hold max_steps)
 *   max_steps    – capacity of out_steps
 *
 * Returns the number of steps written to out_steps. The steps are ordered
 * from largest to smallest, each being a power of two, and their sum equals
 * exit_amount (or the largest possible sum not exceeding it if max_steps is
 * insufficient).
 */
size_t partial_exit_ladder(uint64_t total,
                           uint64_t exit_amount,
                           uint64_t *out_steps,
                           size_t max_steps)
{
    (void)total; /* total is not needed for the paper model */
    size_t count = 0;
    while (exit_amount && count < max_steps) {
        uint64_t step = highest_pow2(exit_amount);
        out_steps[count++] = step;
        exit_amount -= step;
    }
    return count;
}

/* Exported symbol for external linkage */
__attribute__((visibility("default")))
size_t partial_exit_ladder_export(uint64_t total,
                                  uint64_t exit_amount,
                                  uint64_t *out_steps,
                                  size_t max_steps)
{
    return partial_exit_ladder(total, exit_amount, out_steps, max_steps);
}

#include <stdint.h>

double simulate_partial_profit(double entry_price, double current_price, double fraction) {
    if (fraction <= 0.0 || fraction > 1.0 || current_price <= entry_price) {
        return 0.0;
    }
    return (current_price - entry_price) * fraction;
}
#include <stdint.h>

uint64_t paper_scale_partial(uint64_t pos_size, uint64_t unrealized) {
    if (unrealized > (pos_size / 2)) {
        return pos_size / 4;
    }
    if (unrealized > (pos_size / 4)) {
        return pos_size / 8;
    }
    return 0;
}

/* paper-only partial profit scaling */
int32_t paper_partial_scale(int32_t pos, int32_t profit_pct) {
    if (profit_pct <= 0) return pos;
    int32_t scale = (profit_pct > 50) ? 50 : profit_pct;
    return (pos * scale) / 100;
}
