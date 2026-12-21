/* Volume Profile Analysis Module
 * Designed for paper backtests in a freestanding C11 environment.
 * Provides a simple point‑of‑control (POC) calculation.
 */

#include <stddef.h>

/* Tick data: price level and associated traded volume. */
typedef struct {
    double price;
    double volume;
} vp_tick_t;

/* Compute the price level with the highest cumulative volume (POC).
 * Parameters:
 *   ticks   - pointer to an array of vp_tick_t structures.
 *   count   - number of elements in the array.
 *   poc_out - pointer to a double where the POC price will be stored.
 * If count is zero, *poc_out is set to 0.0.
 */
static inline void vp_compute_poc(const vp_tick_t *ticks, size_t count, double *poc_out)
{
    double max_vol = 0.0;
    double poc = 0.0;

    for (size_t i = 0; i < count; ++i) {
        if (ticks[i].volume > max_vol) {
            max_vol = ticks[i].volume;
            poc = ticks[i].price;
        }
    }

    *poc_out = poc;
}

/* Public API wrapper (extern) */
void volume_profile_point_of_control(const vp_tick_t *ticks, size_t count, double *poc_price)
{
    vp_compute_poc(ticks, count, poc_price);
}

/* End of volume_profile.c */
#include <stdint.h>
#include <stddef.h>

uint64_t vp_point_of_control(const uint64_t *prices, const uint64_t *volumes, size_t n) {
    if (!prices || !volumes || n == 0) return 0;
    uint64_t max_v = 0;
    uint64_t poc = 0;
    for (size_t i = 0; i < n; i++) {
        if (volumes[i] > max_v) {
            max_v = volumes[i];
            poc = prices[i];
        }
    }
    return poc;
}
/* paper-only; session volume profile */
static int vp_session(double *vol, int n, double *profile) {
void volume_profile_analyze(const uint64_t *prices, const uint64_t *volumes, uint32_t n) {
    (void)prices; (void)volumes; (void)n;
    /* paper krakenbot only */
}

    if (!vol || !profile || n <= 0) return 0;
    for (int i = 0; i < n; i++) profile[i] = vol[i];
    return n;
}
