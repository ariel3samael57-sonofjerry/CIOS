/*
 * Paper backtest of mean-reversion filters on BTC volatility
 * Freestanding C11, no libc dependencies
 */

#include <stdint.h>
#include <stddef.h>

#define MAX_SAMPLES 10000
#define WINDOW_SIZE 20
#define VOL_WINDOW 14

typedef struct {
    int64_t timestamp;
    int64_t price;        /* fixed-point 1e8 */
    int64_t volume;       /* fixed-point 1e8 */
} price_sample_t;

typedef struct {
    int64_t mean;
    int64_t stddev;
    int64_t upper_band;
    int64_t lower_band;
} bollinger_t;

typedef struct {
    int64_t cash;         /* fixed-point 1e8 */
    int64_t position;     /* fixed-point 1e8 BTC */
    int64_t equity_peak;
    int64_t max_drawdown;
    int trades;
    int wins;
} portfolio_t;

static int64_t isqrt(int64_t x) {
    int64_t r = 0;
    int64_t bit = 1LL << 62;
    while (bit > x) bit >>= 2;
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

static void compute_bollinger(const int64_t *prices, int idx, int window, bollinger_t *out) {
    int64_t sum = 0;
    int64_t sum_sq = 0;
    int start = idx - window + 1;
    if (start < 0) start = 0;
    int count = idx - start + 1;

    for (int i = start; i <= idx; i++) {
        sum += prices[i];
        sum_sq += (prices[i] * prices[i]) / 100000000LL;
    }

    out->mean = sum / count;
    int64_t variance = (sum_sq / count) - ((out->mean * out->mean) / 100000000LL);
    if (variance < 0) variance = 0;
    out->stddev = isqrt(variance * 100000000LL);
    out->upper_band = out->mean + (2 * out->stddev);
    out->lower_band = out->mean - (2 * out->stddev);
}

static int64_t compute_atr(const price_sample_t *samples, int idx, int window) {
    if (idx < 1) return 0;
    int64_t sum = 0;
    int start = idx - window + 1;
    if (start < 1) start = 1;
    int count = idx - start + 1;

    for (int i = start; i <= idx; i++) {
        int64_t high = samples[i].price;
        int64_t low = samples[i].price;
        int64_t prev_close = samples[i-1].price;
        int64_t tr = high - low;
        int64_t tr2 = high > prev_close ? high - prev_close : prev_close - high;
        int64_t tr3 = low > prev_close ? low - prev_close : prev_close - low;
        if (tr2 > tr) tr = tr2;
        if (tr3 > tr) tr = tr3;
        sum += tr;
    }
    return sum / count;
}

static int mean_reversion_signal(const price_sample_t *samples, int idx, const bollinger_t *bb, int64_t atr) {
    int64_t price = samples[idx].price;
    int64_t prev_price = samples[idx-1].price;

    /* Mean reversion: buy at lower band, sell at upper band */
    if (price <= bb->lower_band && prev_price > bb->lower_band) {
        return 1;  /* long signal */
    }
    if (price >= bb->upper_band && prev_price < bb->upper_band) {
        return -1; /* short signal */
    }
    return 0;
}

static void update_portfolio(portfolio_t *pf, int64_t price, int signal, int64_t atr) {
    static int64_t entry_price = 0;
    static int position_side = 0; /* 1=long, -1=short, 0=flat */

    if (signal == 1 && position_side <= 0) {
        /* Close short, open long */
        if (position_side == -1) {
            int64_t pnl = (entry_price - price) * pf->position / 100000000LL;
            pf->cash += pnl;
            if (pnl > 0) pf->wins++;
            pf->trades++;
        }
        pf->position = pf->cash / price;
        pf->cash = 0;
        entry_price = price;
        position_side = 1;
    } else if (signal == -1 && position_side >= 0) {
        /* Close long, open short */
        if (position_side == 1) {
            int64_t pnl = (price - entry_price) * pf->position / 100000000LL;
            pf->cash += pnl;
            if (pnl > 0) pf->wins++;
            pf->trades++;
        }
        pf->position = pf->cash / price;
        pf->cash = 0;
        entry_price = price;
        position_side = -1;
    }

    /* Mark-to-market equity */
    int64_t equity = pf->cash;
    if (position_side == 1) {
        equity += pf->position * price / 100000000LL;
    } else if (position_side == -1) {
        equity += pf->position * (2 * entry_price - price) / 100000000LL;
    }

    if (equity > pf->equity_peak) pf->equity_peak = equity;
    int64_t dd = pf->equity_peak - equity;
    if (dd > pf->max_drawdown) pf->max_drawdown = dd;
}

void run_backtest(const price_sample_t *samples, int n, portfolio_t *result) {
    portfolio_t pf = {0};
    pf.cash = 10000000000LL; /* 100 USD in 1e8 fixed-point */
    pf.equity_peak = pf.cash;

    int64_t prices[MAX_SAMPLES];
    for (int i = 0; i < n; i++) prices[i] = samples[i].price;

    for (int i = VOL_WINDOW; i < n; i++) {
        bollinger_t bb;
        compute_bollinger(prices, i, WINDOW_SIZE, &bb);
        int64_t atr = compute_atr(samples, i, VOL_WINDOW);
        int signal = mean_reversion_signal(samples, i, &bb, atr);
        update_portfolio(&pf, samples[i].price, signal, atr);
    }

    /* Close final position */
    if (pf.position > 0) {
        update_portfolio(&pf, samples[n-1].price, -1, 0);
    }

    *result = pf;
}
