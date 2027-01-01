/* Bollinger Band Squeeze Detector
 * Freestanding C11 implementation for paper strategies.
 * Detects when the Bollinger band width falls below a
 * configurable fraction of the moving average.
 */

#include <stddef.h>
#include <stdbool.h>

/* Compute simple moving average of an array.
 * `data` points to `len` elements.
 * Returns 0.0f for len == 0.
 */
static float sma(const float *data, size_t len)
{
    if (len == 0) return 0.0f;
    float sum = 0.0f;
    for (size_t i = 0; i < len; ++i) {
        sum += data[i];
    }
    return sum / (float)len;
}

/* Compute population standard deviation of an array.
 * Uses the previously computed mean to avoid a second pass.
 */
static float stddev(const float *data, size_t len, float mean)
{
    if (len == 0) return 0.0f;
    float var = 0.0f;
    for (size_t i = 0; i < len; ++i) {
        float diff = data[i] - mean;
        var += diff * diff;
    }
    var /= (float)len;
    /* Use builtin sqrt for freestanding environments */
    return __builtin_sqrtf(var);
}

/* Bollinger squeeze detection.
 * `prices`   : array of closing prices (most recent last)
 * `len`      : number of price points (must be >0)
 * `std_factor`: multiplier for standard deviation (typically 2.0)
 * `threshold`: maximum allowed band width as a fraction of the SMA.
 *
 * Returns true if the current band width is less than
 * `threshold * SMA`, indicating a squeeze.
 */
bool bollinger_squeeze_detect(const float *prices,
                              size_t len,
                              float std_factor,
                              float threshold)
{
    if (len == 0) return false;

    float ma = sma(prices, len);
    float sd = stddev(prices, len, ma);

    float upper = ma + std_factor * sd;
    float lower = ma - std_factor * sd;
    float width = upper - lower;               /* = 2 * std_factor * sd */

    /* Squeeze condition: width less than threshold * SMA */
    return width < (threshold * ma);
}
/* End of bollinger_squeeze.c */
