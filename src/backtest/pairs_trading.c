#include <stdint.h>
#include <stddef.h>
#include <math.h>

#define MAX_SAMPLES 1000
#define WINDOW_SIZE 20
#define ENTRY_ZSCORE 2.0
#define EXIT_ZSCORE 0.5

typedef struct {
    double btc_price;
    double eth_price;
    uint64_t timestamp;
} price_sample_t;

typedef struct {
    double spread;
    double mean;
    double stddev;
    double zscore;
} spread_stats_t;

typedef struct {
    int position;
    double entry_spread;
    double pnl;
    int trades;
} backtest_state_t;

static void compute_spread_stats(const price_sample_t *samples, size_t n, size_t idx, spread_stats_t *out) {
    if (idx < WINDOW_SIZE) {
        out->spread = 0;
        out->mean = 0;
        out->stddev = 0;
        out->zscore = 0;
        return;
    }

    double sum = 0.0;
    for (size_t i = idx - WINDOW_SIZE; i < idx; i++) {
        double spread = log(samples[i].btc_price) - log(samples[i].eth_price);
        sum += spread;
    }
    out->mean = sum / WINDOW_SIZE;

    double var_sum = 0.0;
    for (size_t i = idx - WINDOW_SIZE; i < idx; i++) {
        double spread = log(samples[i].btc_price) - log(samples[i].eth_price);
        double diff = spread - out->mean;
        var_sum += diff * diff;
    }
    out->stddev = sqrt(var_sum / WINDOW_SIZE);

    double current_spread = log(samples[idx].btc_price) - log(samples[idx].eth_price);
    out->spread = current_spread;
    out->zscore = (out->stddev > 0) ? (current_spread - out->mean) / out->stddev : 0;
}

static void generate_synthetic_data(price_sample_t *samples, size_t n) {
    double btc = 50000.0;
    double eth = 3000.0;
    for (size_t i = 0; i < n; i++) {
        double drift_btc = 0.0001 * sin(i * 0.01);
        double drift_eth = 0.0001 * cos(i * 0.01);
        double noise_btc = ((double)rand() / RAND_MAX - 0.5) * 0.02;
        double noise_eth = ((double)rand() / RAND_MAX - 0.5) * 0.02;

        btc *= (1.0 + drift_btc + noise_btc);
        eth *= (1.0 + drift_eth + noise_eth);

        samples[i].btc_price = btc;
        samples[i].eth_price = eth;
        samples[i].timestamp = 1700000000 + i * 3600;
    }
}

double run_pairs_backtest(void) {
    price_sample_t samples[MAX_SAMPLES];
    backtest_state_t state = {0};

    generate_synthetic_data(samples, MAX_SAMPLES);

    for (size_t i = 0; i < MAX_SAMPLES; i++) {
        spread_stats_t stats;
        compute_spread_stats(samples, MAX_SAMPLES, i, &stats);

        if (state.position == 0) {
            if (stats.zscore > ENTRY_ZSCORE) {
                state.position = -1;
                state.entry_spread = stats.spread;
            } else if (stats.zscore < -ENTRY_ZSCORE) {
                state.position = 1;
                state.entry_spread = stats.spread;
            }
        } else if (state.position == 1) {
            if (stats.zscore > -EXIT_ZSCORE) {
                state.pnl += stats.spread - state.entry_spread;
                state.position = 0;
                state.trades++;
            }
        } else if (state.position == -1) {
            if (stats.zscore < EXIT_ZSCORE) {
                state.pnl += state.entry_spread - stats.spread;
                state.position = 0;
                state.trades++;
            }
        }
    }

    return state.pnl;
}
