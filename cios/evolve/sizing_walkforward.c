#include <stdint.h>
#include <stddef.h>

typedef struct {
    double initial_capital;
    double max_position_pct;
    double risk_per_trade_pct;
    double stop_loss_pct;
    double take_profit_pct;
} SizingParams;

typedef struct {
    double equity;
    double pnl;
    int trades;
} SizingResult;

typedef struct {
    double price;
    double volatility;
} MarketState;

static double clamp(double v, double lo, double hi) {
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}

static SizingResult simulate_paper(const SizingParams *p, const MarketState *series, size_t n) {
    SizingResult r = { .equity = p->initial_capital, .pnl = 0.0, .trades = 0 };
    if (!p || !series || n == 0) return r;

    for (size_t i = 0; i < n; i++) {
        double vol = series[i].volatility;
        if (vol <= 0.0) continue;

        double risk_amount = r.equity * (p->risk_per_trade_pct / 100.0);
        double stop_dist = series[i].price * (p->stop_loss_pct / 100.0);
        if (stop_dist <= 0.0) continue;

        double qty = risk_amount / stop_dist;
        double max_qty = (r.equity * (p->max_position_pct / 100.0)) / series[i].price;
        if (qty > max_qty) qty = max_qty;
        if (qty <= 0.0) continue;

        double tp_dist = series[i].price * (p->take_profit_pct / 100.0);
        double win_prob = 0.5 + (0.5 * (1.0 - vol));
        win_prob = clamp(win_prob, 0.1, 0.9);

        double expected_pnl = qty * (win_prob * tp_dist - (1.0 - win_prob) * stop_dist);
        r.equity += expected_pnl;
        r.pnl += expected_pnl;
        r.trades++;

        if (r.equity <= 0.0) break;
    }
    return r;
}

static double objective(const SizingResult *r) {
    if (!r || r->trades == 0) return -1e9;
    double sharpe_like = r->pnl / (r->trades * 1e-6 + 1.0);
    return sharpe_like;
}

static SizingParams grid_search(const MarketState *train, size_t n_train,
                                const MarketState *valid, size_t n_valid) {
    SizingParams best = { .initial_capital = 10000.0, .max_position_pct = 20.0,
                          .risk_per_trade_pct = 1.0, .stop_loss_pct = 2.0,
                          .take_profit_pct = 4.0 };
    double best_score = -1e18;

    for (double risk = 0.5; risk <= 3.0; risk += 0.5) {
        for (double stop = 1.0; stop <= 5.0; stop += 1.0) {
            for (double tp = 2.0; tp <= 8.0; tp += 2.0) {
                SizingParams p = best;
                p.risk_per_trade_pct = risk;
                p.stop_loss_pct = stop;
                p.take_profit_pct = tp;

                SizingResult tr = simulate_paper(&p, train, n_train);
                if (tr.trades < 5) continue;

                SizingResult va = simulate_paper(&p, valid, n_valid);
                double score = objective(&va);
                if (score > best_score) {
                    best_score = score;
                    best = p;
                }
            }
        }
    }
    return best;
}

SizingParams walkforward_optimize(const MarketState *series, size_t n,
                                   size_t train_len, size_t valid_len) {
    SizingParams out = { .initial_capital = 10000.0, .max_position_pct = 20.0,
                         .risk_per_trade_pct = 1.0, .stop_loss_pct = 2.0,
                         .take_profit_pct = 4.0 };
    if (!series || n < train_len + valid_len) return out;

    size_t start = 0;
    while (start + train_len + valid_len <= n) {
        const MarketState *train = &series[start];
        const MarketState *valid = &series[start + train_len];

        SizingParams candidate = grid_search(train, train_len, valid, valid_len);
        out = candidate;
        start += valid_len;
    }
    return out;
}

int test_walkforward_basic(void) {
    MarketState series[10] = {
        {100.0, 0.02}, {101.0, 0.02}, {102.0, 0.03}, {103.0, 0.02},
        {104.0, 0.04}, {105.0, 0.03}, {106.0, 0.02}, {107.0, 0.05},
        {108.0, 0.03}, {109.0, 0.02}
    };
    SizingParams p = walkforward_optimize(series, 10, 4, 2);
    if (p.initial_capital != 10000.0) return 1;
    if (p.risk_per_trade_pct < 0.5 || p.risk_per_trade_pct > 3.0) return 1;
    if (p.stop_loss_pct < 1.0 || p.stop_loss_pct > 5.0) return 1;
    if (p.take_profit_pct < 2.0 || p.take_profit_pct > 8.0) return 1;
    return 0;
}

int test_walkforward_insufficient_data(void) {
    MarketState series[3] = {
        {100.0, 0.02}, {101.0, 0.02}, {102.0, 0.03}
    };
    SizingParams p = walkforward_optimize(series, 3, 4, 2);
    if (p.risk_per_trade_pct != 1.0) return 1;
    if (p.stop_loss_pct != 2.0) return 1;
    return 0;
}

int test_simulate_paper_no_trades(void) {
    SizingParams p = { .initial_capital = 10000.0, .max_position_pct = 20.0,
                       .risk_per_trade_pct = 1.0, .stop_loss_pct = 2.0,
                       .take_profit_pct = 4.0 };
    MarketState series[2] = { {100.0, 0.0}, {101.0, 0.0} };
    SizingResult r = simulate_paper(&p, series, 2);
    if (r.trades != 0) return 1;
    if (r.equity != 10000.0) return 1;
    return 0;
}

int test_simulate_paper_positive_pnl(void) {
    SizingParams p = { .initial_capital = 10000.0, .max_position_pct = 50.0,
                       .risk_per_trade_pct = 2.0, .stop_loss_pct = 1.0,
                       .take_profit_pct = 3.0 };
    MarketState
