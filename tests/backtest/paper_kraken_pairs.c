/* Paper Kraken: Backtest harness for pairs trading on ETH/BTC */
/* Freestanding C11, no libc */

#include <stdint.h>
#include <stddef.h>

#define MAX_CANDLES 10000
#define PAIR_ETH_BTC 0

typedef struct {
    uint64_t timestamp;
    double open;
    double high;
    double low;
    double close;
    double volume;
} candle_t;

typedef struct {
    candle_t eth_usd[MAX_CANDLES];
    candle_t btc_usd[MAX_CANDLES];
    size_t count;
} market_data_t;

typedef struct {
    double zscore;
    double hedge_ratio;
    double mean;
    double stddev;
} pair_state_t;

typedef struct {
    double equity;
    double position_eth;
    double position_btc;
    int trades;
    double pnl;
} portfolio_t;

static double calc_spread(const candle_t *eth, const candle_t *btc, double hedge) {
    return eth->close - hedge * btc->close;
}

static void update_pair_state(pair_state_t *st, double spread, size_t window) {
    static double spreads[MAX_CANDLES];
    static size_t idx = 0;
    static size_t filled = 0;

    spreads[idx] = spread;
    idx = (idx + 1) % window;
    if (filled < window) filled++;

    double sum = 0.0;
    for (size_t i = 0; i < filled; i++) sum += spreads[i];
    st->mean = sum / filled;

    double var = 0.0;
    for (size_t i = 0; i < filled; i++) {
        double d = spreads[i] - st->mean;
        var += d * d;
    }
    st->stddev = (filled > 1) ? __builtin_sqrt(var / (filled - 1)) : 0.0;

    st->zscore = (st->stddev > 0) ? (spread - st->mean) / st->stddev : 0.0;
}

static void execute_signal(portfolio_t *pf, const candle_t *eth, const candle_t *btc,
                           double zscore, double hedge, double threshold, double size) {
    if (zscore > threshold && pf->position_eth <= 0) {
        pf->position_eth = size;
        pf->position_btc = -size * hedge;
        pf->trades++;
    } else if (zscore < -threshold && pf->position_eth >= 0) {
        pf->position_eth = -size;
        pf->position_btc = size * hedge;
        pf->trades++;
    } else if ((zscore > -0.5 && zscore < 0.5) && (pf->position_eth != 0 || pf->position_btc != 0)) {
        double pnl_eth = pf->position_eth * (eth->close - eth->open);
        double pnl_btc = pf->position_btc * (btc->close - btc->open);
        pf->pnl += pnl_eth + pnl_btc;
        pf->equity += pnl_eth + pnl_btc;
        pf->position_eth = 0;
        pf->position_btc = 0;
    }
}

void backtest_pairs(const market_data_t *data, double hedge_ratio, double entry_z,
                    double exit_z, double position_size, portfolio_t *result) {
    pair_state_t state = {0};
    portfolio_t pf = {.equity = 10000.0, .position_eth = 0, .position_btc = 0, .trades = 0, .pnl = 0};

    for (size_t i = 1; i < data->count; i++) {
        double spread = calc_spread(&data->eth_usd[i], &data->btc_usd[i], hedge_ratio);
        update_pair_state(&state, spread, 20);

        if (i >= 20) {
            execute_signal(&pf, &data->eth_usd[i], &data->btc_usd[i],
                           state.zscore, hedge_ratio, entry_z, position_size);
        }

        if (pf.position_eth != 0 || pf.position_btc != 0) {
            double pnl_eth = pf.position_eth * (data->eth_usd[i].close - data->eth_usd[i-1].close);
            double pnl_btc = pf.position_btc * (data->btc_usd[i].close - data->btc_usd[i-1].close);
            pf.equity += pnl_eth + pnl_btc;
        }
    }

    *result = pf;
}
