/* SPDX-License-Identifier: Apache-2.0 */
/* CIOS kernel — paper-evolve volatility-targeted position sizing header */
/* Freestanding C11, no libc. */

#ifndef CIOS_RISK_VOL_SIZING_H
#define CIOS_RISK_VOL_SIZING_H

#include <stdint.h>
#include <stddef.h>

#define VOL_WINDOW_MAX 256
#define VOL_TARGET_BPS 1500

struct vol_context {
    int64_t log_returns[VOL_WINDOW_MAX];
    size_t count;
    size_t head;
    int64_t sum;
    int64_t sum_sq;
};

void vol_init(struct vol_context *ctx);
void vol_add_return(struct vol_context *ctx, int64_t log_ret_bps);
int64_t vol_estimate_annualized_bps(const struct vol_context *ctx);
int64_t vol_position_size_bps(const struct vol_context *ctx, int64_t equity_bps, int64_t max_leverage_bps);
int64_t vol_log_return_bps(int64_t price_now, int64_t price_prev);

#endif /* CIOS_RISK_VOL_SIZING_H */
