#include <stdint.h>
#include <stdbool.h>

typedef struct {
    const char *symbol;
    double price;
    double weight;
} Asset;

typedef struct {
    Asset assets[8];
    int count;
    bool paper_only;
} Portfolio;

double backtest_portfolio(const Portfolio *p, const double *prices, int steps) {
    if (!p || !p->paper_only || !prices || steps <= 0) return 0.0;
    if (p->count <= 0 || p->count > 8) return 0.0;

    double total_value = 0.0;
    for (int i = 0; i < p->count; i++) {
        if (p->assets[i].weight < 0.0 || p->assets[i].weight > 1.0) return 0.0;
        total_value += p->assets[i].weight * prices[i];
    }

    double max_drawdown = 0.0;
    double peak = total_value;
    for (int t = 1; t < steps; t++) {
        double val = 0.0;
        for (int i = 0; i < p->count; i++) {
            val += p->assets[i].weight * prices[t * p->count + i];
        }
        if (val > peak) peak = val;
        double dd = (peak - val) / peak;
        if (dd > max_drawdown) max_drawdown = dd;
    }
    return max_drawdown;
}

int test_backtest_portfolio(void) {
    Portfolio p = {
        .assets = {{"BTC", 1.0, 0.5}, {"ETH", 1.0, 0.5}},
        .count = 2,
        .paper_only = true
    };
    double prices[] = {1.0, 1.0, 0.8, 0.8, 0.9, 0.9};
    double dd = backtest_portfolio(&p, prices, 3);
    return (dd > 0.0 && dd < 0.2) ? 0 : 1;
}
