#include <stdint.h>
#include <math.h>

#define ADX_PERIOD 14
#define ADX_THRESHOLD 25.0

typedef struct {
    double high;
    double low;
    double close;
} ohlc_t;

typedef struct {
    double plus_di;
    double minus_di;
    double adx;
} adx_t;

static double atr(const ohlc_t *data, int idx, int period)
{
    double sum = 0.0;
    for (int i = idx - period + 1; i <= idx; i++) {
        double tr = fmax(data[i].high - data[i].low,
                     fmax(fabs(data[i].high - data[i-1].close),
                          fabs(data[i].low - data[i-1].close)));
        sum += tr;
    }
    return sum / period;
}

static adx_t compute_adx(const ohlc_t *data, int idx)
{
    adx_t result = {0};
    if (idx < ADX_PERIOD) return result;

    double plus_dm_sum = 0.0, minus_dm_sum = 0.0;
    double atr_val = atr(data, idx, ADX_PERIOD);

    for (int i = idx - ADX_PERIOD + 1; i <= idx; i++) {
        double up_move = data[i].high - data[i-1].high;
        double down_move = data[i-1].low - data[i].low;

        double plus_dm = (up_move > down_move && up_move > 0) ? up_move : 0;
        double minus_dm = (down_move > up_move && down_move > 0) ? down_move : 0;

        plus_dm_sum += plus_dm;
        minus_dm_sum += minus_dm;
    }

    result.plus_di = (atr_val > 0) ? (100.0 * plus_dm_sum / (ADX_PERIOD * atr_val)) : 0;
    result.minus_di = (atr_val > 0) ? (100.0 * minus_dm_sum / (ADX_PERIOD * atr_val)) : 0;

    double dx = fabs(result.plus_di - result.minus_di);
    double di_sum = result.plus_di + result.minus_di;
    result.adx = (di_sum > 0) ? (100.0 * dx / di_sum) : 0;

    return result;
}

double fitness_with_adx(const ohlc_t *data, int len, double base_fitness)
{
    if (len < ADX_PERIOD + 1) return base_fitness;

    adx_t adx = compute_adx(data, len - 1);

    double weight = 1.0;
    if (adx.adx > ADX_THRESHOLD) {
        weight = 1.0 + (adx.adx - ADX_THRESHOLD) / 100.0;
    }

    return base_fitness * weight;
}
#include <stdint.h>
double kraken_fitness(double ret, double turnover, double lambda) {
    return ret - lambda * turnover;
}
