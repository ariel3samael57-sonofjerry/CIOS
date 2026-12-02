/* SPDX-License-Identifier: Apache-2.0 */
/* CIOS kernel — paper-evolve volatility-targeted position sizing */
/* Freestanding C11, no libc. */

#include <stdint.h>
#include <stddef.h>

#define VOL_WINDOW_MAX 256
#define VOL_TARGET_BPS 1500  /* 15% annualized target */
#define TRADING_DAYS 252

struct vol_context {
    int64_t log_returns[VOL_WINDOW_MAX];
    size_t count;
    size_t head;
    int64_t sum;
    int64_t sum_sq;
};

static inline int64_t mul_div(int64_t a, int64_t b, int64_t c)
{
    __int128 num = (__int128)a * (__int128)b;
    return (int64_t)(num / c);
}

static inline int64_t isqrt_int64(int64_t x)
{
    int64_t r = 0;
    int64_t bit = (int64_t)1 << 62;
    while (bit > x)
        bit >>= 2;
    while (bit) {
        if (x >= r + bit) {
            x -= r + bit;
            r = (r >> 1) + bit;
        } else {
            r >>= 1;
        }
        bit >>= 2;
    }
    return r;
}

void vol_init(struct vol_context *ctx)
{
    ctx->count = 0;
    ctx->head = 0;
    ctx->sum = 0;
    ctx->sum_sq = 0;
}

void vol_add_return(struct vol_context *ctx, int64_t log_ret_bps)
{
    if (ctx->count == VOL_WINDOW_MAX) {
        int64_t old = ctx->log_returns[ctx->head];
        ctx->sum -= old;
        ctx->sum_sq -= mul_div(old, old, 10000);
    } else {
        ctx->count++;
    }
    ctx->log_returns[ctx->head] = log_ret_bps;
    ctx->sum += log_ret_bps;
    ctx->sum_sq += mul_div(log_ret_bps, log_ret_bps, 10000);
    ctx->head = (ctx->head + 1) % VOL_WINDOW_MAX;
}

int64_t vol_estimate_annualized_bps(const struct vol_context *ctx)
{
    if (ctx->count < 2)
        return 0;

    int64_t mean = ctx->sum / (int64_t)ctx->count;
    int64_t variance = ctx->sum_sq / (int64_t)ctx->count - mul_div(mean, mean, 10000);
    if (variance <= 0)
        return 0;

    int64_t daily_vol_bps = isqrt_int64(variance);
    return mul_div(daily_vol_bps, isqrt_int64(TRADING_DAYS), 100);
}

int64_t vol_position_size_bps(const struct vol_context *ctx, int64_t equity_bps, int64_t max_leverage_bps)
{
    int64_t ann_vol = vol_estimate_annualized_bps(ctx);
    if (ann_vol == 0)
        return 0;

    int64_t target_vol = VOL_TARGET_BPS;
    int64_t size = mul_div(target_vol, equity_bps, ann_vol);

    if (size > max_leverage_bps)
        size = max_leverage_bps;
    if (size < 0)
        size = 0;

    return size;
}

int64_t vol_log_return_bps(int64_t price_now, int64_t price_prev)
{
    if (price_prev <= 0 || price_now <= 0)
        return 0;

    int64_t ratio_num = price_now;
    int64_t ratio_den = price_prev;

    int64_t ln2 = 6931; /* ln(2) * 10000 */
    int64_t result = 0;

    while (ratio_num >= ratio_den * 2) {
        ratio_den <<= 1;
        result += ln2;
    }
    while (ratio_num * 2 <= ratio_den) {
        ratio_num <<= 1;
        result -= ln2;
    }

    int64_t x = mul_div(ratio_num - ratio_den, 10000, ratio_den);
    int64_t term = x;
    int64_t x2 = mul_div(x, x, 10000);
    int64_t denom = 3;
    int sign = -1;

    while (term > 10 || term < -10) {
        term = mul_div(term, x2, 10000);
        result += sign * mul_div(term, 10000, denom);
        denom += 2;
        sign = -sign;
    }

    return result;
}
