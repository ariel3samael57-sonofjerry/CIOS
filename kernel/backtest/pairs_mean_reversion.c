/*
 * Paper backtest: mean-reversion pairs on Kraken majors
 * Freestanding C11, no libc. Offline harness only.
 */
#include <stdint.h>
#include <stddef.h>

#define PAIRS_MAX 16
#define LOOKBACK  200
#define Z_ENTRY   2.0
#define Z_EXIT    0.5
#define FEE_BPS   5

typedef struct {
    const char *sym_a;
    const char *sym_b;
} pair_t;

static const pair_t kraken_majors[] = {
    {"XBT/USD", "ETH/USD"},
    {"XBT/USD", "SOL/USD"},
    {"ETH/USD", "SOL/USD"},
    {"XBT/USD", "ADA/USD"},
    {"ETH/USD", "ADA/USD"},
    {"SOL/USD", "ADA/USD"},
    {"XBT/USD", "DOT/USD"},
    {"ETH/USD", "DOT/USD"},
};
static const size_t kraken_majors_len = sizeof(kraken_majors) / sizeof(kraken_majors[0]);

typedef struct {
    double price_a[LOOKBACK];
    double price_b[LOOKBACK];
    size_t   len;
} window_t;

static double mean(const double *x, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += x[i];
    return n ? s / n : 0.0;
}

static double stddev(const double *x, size_t n, double mu) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = x[i] - mu;
        s += d * d;
    }
    return n > 1 ? __builtin_sqrt(s / (n - 1)) : 0.0;
}

static double hedge_ratio(const double *a, const double *b, size_t n) {
    double ma = mean(a, n), mb = mean(b, n);
    double cov = 0.0, var_b = 0.0;
    for (size_t i = 0; i < n; i++) {
        double da = a[i] - ma;
        double db = b[i] - mb;
        cov += da * db;
        var_b += db * db;
    }
    return var_b > 0.0 ? cov / var_b : 1.0;
}

static void update_window(window_t *w, double pa, double pb) {
    if (w->len < LOOKBACK) {
        w->price_a[w->len] = pa;
        w->price_b[w->len] = pb;
        w->len++;
    } else {
        for (size_t i = 1; i < LOOKBACK; i++) {
            w->price_a[i - 1] = w->price_a[i];
            w->price_b[i - 1] = w->price_b[i];
        }
        w->price_a[LOOKBACK - 1] = pa;
        w->price_b[LOOKBACK - 1] = pb;
    }
}

typedef struct {
    double equity;
    double position_a;
    double position_b;
    int    state;        /* 0 flat, 1 long spread, -1 short spread */
    double entry_z;
} account_t;

static void account_init(account_t *ac) {
    ac->equity = 100000.0;
    ac->position_a = 0.0;
    ac->position_b = 0.0;
    ac->state = 0;
    ac->entry_z = 0.0;
}

static double spread_value(const account_t *ac, double pa, double pb, double hr) {
    return ac->position_a * pa + ac->position_b * pb;
}

static void execute_trade(account_t *ac, double pa, double pb, double hr, int target_state) {
    double notional = ac->equity * 0.1; /* 10% per trade */
    double qty_a = notional / pa;
    double qty_b = -qty_a * hr;

    double fee = (qty_a * pa + qty_b * pb) * (FEE_BPS / 10000.0);
    if (fee < 0) fee = -fee;

    if (target_state == 1) {      /* long spread: long A, short B */
        ac->position_a = qty_a;
        ac->position_b = qty_b;
    } else if (target_state == -1) { /* short spread: short A, long B */
        ac->position_a = -qty_a;
        ac->position_b = -qty_b;
    } else {                      /* flat */
        ac->position_a = 0.0;
        ac->position_b = 0.0;
    }
    ac->equity -= fee;
    ac->state = target_state;
}

static void mark_to_market(account_t *ac, double pa, double pb) {
    double pnl = ac->position_a * pa + ac->position_b * pb;
    ac->equity += pnl;
    ac->position_a = 0.0;
    ac->position_b = 0.0;
}

int run_pairs_backtest(const double *prices_a, const double *prices_b, size_t n,
                       double *out_equity_curve, size_t *out_len) {
    if (n < LOOKBACK + 1) return -1;

    window_t win = {0};
    account_t ac;
    account_init(&ac);

    size_t eq_idx = 0;
    out_equity_curve[eq_idx++] = ac.equity;

    for (size_t i = 0; i < n; i++) {
        double pa = prices_a[i];
        double pb = prices_b[i];
        update_window(&win, pa, pb);

        if (win.len < LOOKBACK) continue;

        double hr = hedge_ratio(win.price_a, win.price_b, LOOKBACK);
        double spread[LOOKBACK];
        for (size_t j = 0; j < LOOKBACK; j++)
            spread[j] = win.price_a[j] - hr * win.price_b[j];

        double mu = mean(spread, LOOKBACK);
        double sd = stddev(spread, LOOKBACK, mu);
        if (sd <= 0.0) continue;

        double z = (spread[LOOKBACK - 1] - mu) / sd;

        if (ac.state == 0) {
            if (z > Z_ENTRY) {
                execute_trade(&ac, pa, pb, hr, -1);
                ac.entry_z = z;
            } else if (z < -Z_ENTRY) {
                execute_trade(&ac, pa, pb, hr, 1);
                ac.entry_z = z;
            }
        } else if (ac.state == 1) { /* long spread */
            if (z >= -Z_EXIT) {
                mark_to_market(&ac, pa, pb);
            }
        } else if (ac.state == -1) { /* short spread */
            if (z <= Z_EXIT) {
                mark_to_market(&ac, pa, pb);
            }
        }

        if (eq_idx < *out_len)
            out_equity_curve[eq_idx++] = ac.equity;
    }

    if (ac.state != 0) {
        double pa = prices_a[n - 1];
        double pb = prices_b[n - 1];
        mark_to_market(&ac, pa, pb);
        if (eq_idx < *out_len)
            out_equity_curve[eq_idx++] = ac.equity;
    }

    *out_len = eq_idx;
    return 0;
}

/* Paper harness entry point */
void paper_backtest_kraken_majors(void) {
    /* Synthetic price series for offline test; replace with CSV loader in CI */
    static double xbt[500], eth[500], sol[500], ada[500], dot[500];
    for (size_t i = 0; i < 500; i++) {
        double t = i * 0.01;
        xbt[i] = 50000 + 2000 * __builtin_sin(t) + 500 * __builtin_sin(t * 3.7);
        eth[i] = 3000  +  200 * __builtin_sin(t + 0.5) + 100 * __builtin_sin(t * 2.3);
        sol[i] = 100   +   20 * __builtin_sin(t + 1.2) +  15 * __builtin_sin(t * 4.1);
        ada[i] = 0.5   +  0.1 * __builtin_sin(t + 2.0) + 0.05 * __builtin_sin(t * 1.9);
        dot[i] = 7.0   +  1.0 * __builtin_sin(t + 0.8) + 0.3  * __builtin_sin(t * 3.1);
    }

    double equity[500];
    size_t eq_len = 500;

    const double *series[] = {xbt, eth, sol, ada, dot};
    const char *names[] = {"XBT", "ETH", "SOL", "ADA", "DOT"};

    for (size_t p = 0; p < kraken_majors_len; p++) {
        size_t ia = 0, ib = 0;
        for (size_t k = 0; k < 5; k++) {
            if (kraken_majors[p].sym_a[0] == names[k][0]) ia = k;
            if (kraken_majors[p].sym_b[0] == names[k][0]) ib = k;
        }
        run_pairs_backtest(series[ia], series[ib], 500, equity, &eq_len);
    }
}
