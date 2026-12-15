/* ADX (Average Directional Index) trend strength filter for paper strategies.
 * Freestanding C11 implementation, integer arithmetic, scaled by 1000.
 * No external dependencies; suitable for x86_64/aarch64/riscv64 kernels.
 */

#include <stdint.h>

/* State holder for incremental ADX calculation. */
struct adx_state {
    uint32_t period;          /* smoothing period */
    int32_t  prev_high;       /* previous bar high */
    int32_t  prev_low;        /* previous bar low */
    int32_t  prev_close;      /* previous bar close */
    uint32_t tr_sum;          /* sum of True Range */
    int32_t  plus_dm_sum;     /* sum of +DM */
    int32_t  minus_dm_sum;    /* sum of -DM */
    uint32_t count;           /* number of processed bars */
};

/* Initialise ADX state. Must be called before first update. */
static inline void adx_init(struct adx_state *s, uint32_t period,
                            int32_t init_high, int32_t init_low, int32_t init_close)
{
    s->period = period;
    s->prev_high = init_high;
    s->prev_low = init_low;
    s->prev_close = init_close;
    s->tr_sum = 0;
    s->plus_dm_sum = 0;
    s->minus_dm_sum = 0;
    s->count = 0;
}

/* Update state with a new bar; returns current ADX scaled by 1000.
 * If insufficient data, returns 0. */
static inline uint32_t adx_update(struct adx_state *s,
                                  int32_t high, int32_t low, int32_t close)
{
    int32_t tr1 = high - low;
    int32_t tr2 = high - s->prev_close;
    if (tr2 < 0) tr2 = -tr2;
    int32_t tr3 = low - s->prev_close;
    if (tr3 < 0) tr3 = -tr3;
    int32_t tr = tr1;
    if (tr2 > tr) tr = tr2;
    if (tr3 > tr) tr = tr3;

    int32_t up_move = high - s->prev_high;
    int32_t down_move = s->prev_low - low;
    int32_t plus_dm = 0;
    int32_t minus_dm = 0;
    if (up_move > 0 && up_move > down_move) plus_dm = up_move;
    if (down_move > 0 && down_move > up_move) minus_dm = down_move;

    s->tr_sum += (uint32_t)tr;
    s->plus_dm_sum += plus_dm;
    s->minus_dm_sum += minus_dm;
    s->count++;

    /* After 'period' bars we start smoothing. */
    if (s->count < s->period) {
        s->prev_high = high;
        s->prev_low = low;
        s->prev_close = close;
        return 0;
    }

    if (s->count == s->period) {
        /* First smoothed values are simple sums. */
        /* nothing extra needed */
    } else {
        /* Wilder's smoothing */
        s->tr_sum = s->tr_sum - (s->tr_sum / s->period) + (uint32_t)tr;
        s->plus_dm_sum = s->plus_dm_sum - (s->plus_dm_sum / s->period) + plus_dm;
        s->minus_dm_sum = s->minus_dm_sum - (s->minus_dm_sum / s->period) + minus_dm;
    }

    /* Calculate DI+ and DI- scaled by 1000 */
    uint32_t di_plus = 0, di_minus = 0;
    if (s->tr_sum != 0) {
        di_plus = (uint32_t)((int64_t)s->plus_dm_sum * 1000 / s->tr_sum);
        di_minus = (uint32_t)((int64_t)s->minus_dm_sum * 1000 / s->tr_sum);
    }

    uint32_t diff = di_plus > di_minus ? di_plus - di_minus : di_minus - di_plus;
    uint32_t sum = di_plus + di_minus;
    uint32_t dx = sum ? (uint32_t)((int64_t)diff * 1000 / sum) : 0;

    /* Simple moving average of DX for ADX */
    static uint32_t adx_ma = 0;
    if (s->count == s->period) {
        adx_ma = dx;
    } else {
        adx_ma = (adx_ma * (s->period - 1) + dx) / s->period;
    }

    s->prev_high = high;
    s->prev_low = low;
    s->prev_close = close;

