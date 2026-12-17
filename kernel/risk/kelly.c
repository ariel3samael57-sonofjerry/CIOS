/* Kelly-criterion position sizing stub for paper risk module.
double kelly_fraction(double win_prob, double odds) {
    if (win_prob <= 0.0 || win_prob >= 1.0 || odds <= 0.0) return 0.0;
    double q = 1.0 - win_prob;
    double f = (odds * win_prob - q) / odds;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}

 * Freestanding C11, no libc. Paper/testnet only. */
double kelly_fraction(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}


#include <stddef.h>
#include <stdint.h>

/* Fixed-point Q16.16 for kernel arithmetic without FPU. */
typedef int32_t q16_t;

#define Q16_ONE     ((q16_t)0x00010000)
#define Q16_HALF    ((q16_t)0x00008000)
#define Q16_FROM_INT(x) ((q16_t)((x) << 16))
#define Q16_TO_INT(x)   ((int)((x) >> 16))

/* Multiply two Q16.16 values, return Q16.16. */
static inline q16_t q16_mul(q16_t a, q16_t b)
{
    return (q16_t)(((int64_t)a * (int64_t)b) >> 16);
}

/* Divide two Q16.16 values, return Q16.16. */
static inline q16_t q16_div(q16_t a, q16_t b)
{
    return (q16_t)(((int64_t)a << 16) / (int64_t)b);
}

/* Kelly fraction: f* = (p * (b + 1) - 1) / b
 * p = win probability (Q16.16, 0..1)
 * b = net odds (Q16.16, >0)
 * Returns fraction of capital to risk (Q16.16), clamped to [0, 1]. */
q16_t kelly_fraction(q16_t p, q16_t b)
{
    if (p <= 0 || b <= 0)
        return 0;

    /* b + 1 */
    q16_t b_plus_1 = b + Q16_ONE;

    /* p * (b + 1) */
    q16_t num = q16_mul(p, b_plus_1);

    /* p * (b + 1) - 1 */
    if (num <= Q16_ONE)
        return 0;
    num -= Q16_ONE;

    /* (p * (b + 1) - 1) / b */
    q16_t f = q16_div(num, b);

    /* Clamp to [0, 1] */
    if (f < 0)
        return 0;
    if (f > Q16_ONE)
        return Q16_ONE;
    return f;
}

/* Half-Kelly: conservative sizing for paper trading. */
q16_t kelly_half(q16_t p, q16_t b)
{
    q16_t f = kelly_fraction(p, b);
    return q16_mul(f, Q16_HALF);
}

/* Quarter-Kelly: ultra-conservative for testnet. */
q16_t kelly_quarter(q16_t p, q16_t b)
{
    q16_t f = kelly_fraction(p, b);
    return q16_mul(f, (q16_t)0x00004000); /* 0.25 in Q16.16 */
}

/* Position size from equity and Kelly fraction.
 * equity = account equity in base currency (Q16.16)
 * f = Kelly fraction (Q16.16)
 * Returns position size in base currency (Q16.16). */
q16_t kelly_position_size(q16_t equity, q16_t f)
{
    if (equity <= 0 || f <= 0)
        return 0;
    return q16_mul(equity, f);
}
#include <stdint.h>

/* paper-only Kelly sizing; no mainnet, no keys */
uint64_t kelly_size(uint64_t bank, uint64_t p_bps, uint64_t b_bps) {
    if (p_bps > 10000 || b_bps == 0) return 0;
    uint64_t q = 10000 - p_bps;
    int64_t num = (int64_t)p_bps * b_bps - q * 10000;
    if (num <= 0) return 0;
    uint64_t f = (uint64_t)num / (b_bps * 10000);
    return (f > 10000) ? bank : (bank * f) / 10000;
}
