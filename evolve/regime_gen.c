#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef enum {
    REGIME_TREND_UP   = 0,
    REGIME_TREND_DOWN = 1,
    REGIME_RANGE      = 2,
    REGIME_VOLATILE   = 3,
    REGIME_CRASH      = 4,
    REGIME_COUNT      = 5
} regime_type_e;

typedef struct {
    uint64_t timestamp;
    double open;
    double high;
    double low;
    double close;
    double volume;
    regime_type_e regime;
} ohlcv_regime_t;

static uint64_t rng_state = 0x9e3779b97f4a7c15ULL;

static inline uint64_t rng_next(void) {
    rng_state ^= rng_state >> 12;
    rng_state ^= rng_state << 25;
    rng_state ^= rng_state >> 27;
    return rng_state * 0x2545F4914F6CDD1DULL;
}

static inline double rng_double(void) {
    return (double)(rng_next() >> 11) * (1.0 / 9007199254740992.0);
}

static inline double rng_normal(double mean, double stddev) {
    double u1 = rng_double();
    double u2 = rng_double();
    double z = sqrt(-2.0 * log(u1 + 1e-15)) * cos(2.0 * M_PI * u2);
    return mean + z * stddev;
}

void regime_gen_seed(uint64_t seed) {
    rng_state = seed ? seed : 0x9e3779b97f4a7c15ULL;
}

static double regime_step(double price, regime_type_e regime, double *trend) {
    double drift = 0.0, vol = 0.01;
    switch (regime) {
        case REGIME_TREND_UP:   drift = 0.0005; vol = 0.008; *trend += 0.0001; break;
        case REGIME_TREND_DOWN: drift = -0.0005; vol = 0.008; *trend -= 0.0001; break;
        case REGIME_RANGE:      drift = -*trend * 0.1; vol = 0.005; break;
        case REGIME_VOLATILE:   drift = 0.0; vol = 0.025; break;
        case REGIME_CRASH:      drift = -0.005; vol = 0.04; break;
    }
    return price * (1.0 + drift + rng_normal(0.0, vol));
}

size_t regime_gen_dataset(ohlcv_regime_t *out, size_t max_rows, uint64_t start_ts, double start_price) {
    if (!out || max_rows == 0) return 0;

    double price = start_price > 0 ? start_price : 100.0;
    double trend = 0.0;
    regime_type_e regime = REGIME_RANGE;
    size_t regime_remaining = 50 + (rng_next() % 200);
    uint64_t ts = start_ts;

    for (size_t i = 0; i < max_rows; i++) {
        if (regime_remaining == 0) {
            regime = (regime_type_e)(rng_next() % REGIME_COUNT);
            regime_remaining = 50 + (rng_next() % 300);
            trend = 0.0;
        }
        regime_remaining--;

        double o = price;
        double c = regime_step(price, regime, &trend);
        double spread = fabs(c - o) * 0.5 + price * 0.001 * rng_double();
        double h = fmax(o, c) + spread;
        double l = fmin(o, c) - spread;
        double v = 1000.0 + rng_double() * 50000.0;
        if (regime == REGIME_VOLATILE || regime == REGIME_CRASH) v *= 3.0;

        out[i] = (ohlcv_regime_t){ts, o, h, l, c, v, regime};
        price = c;
        ts += 60;
    }
    return max_rows;
}

void regime_gen_write_csv(const ohlcv_regime_t *data, size_t rows, FILE *fp) {
    if (!data || !fp) return;
    fprintf(fp, "timestamp,open,high,low,close,volume,regime\n");
    for (size_t i = 0; i < rows; i++) {
        fprintf(fp, "%llu,%.8f,%.8f,%.8f,%.8f,%.2f,%d\n",
                (unsigned long long)data[i].timestamp,
                data[i].open, data[i].high, data[i].low, data[i].close,
                data[i].volume, data[i].regime);
    }
}

