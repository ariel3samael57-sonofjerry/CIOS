#include <stdio.h>
#include <assert.h>
#include "cios/risk.h"

static void test_position_sizing_deterministic(void) {
    cios_risk_config_t cfg = {
        .max_position_pct = 0.05,
        .max_drawdown_pct = 0.10,
        .min_order_size = 10.0,
        .slippage_bps = 5
    };

    double equity = 10000.0;
    double price = 100.0;

    double size1 = cios_risk_position_size(&cfg, equity, price);
    double size2 = cios_risk_position_size(&cfg, equity, price);

    assert(size1 == size2);
    assert(size1 > 0.0);
    assert(size1 <= (equity * cfg.max_position_pct) / price);
}

static void test_position_sizing_min_order(void) {
    cios_risk_config_t cfg = {
        .max_position_pct = 0.05,
        .max_drawdown_pct = 0.10,
        .min_order_size = 1000.0,
        .slippage_bps = 5
    };

    double equity = 100.0;
    double price = 100.0;

    double size = cios_risk_position_size(&cfg, equity, price);
    assert(size == 0.0);
}

static void test_position_sizing_zero_equity(void) {
    cios_risk_config_t cfg = {
        .max_position_pct = 0.05,
        .max_drawdown_pct = 0.10,
        .min_order_size = 10.0,
        .slippage_bps = 5
    };

    double equity = 0.0;
    double price = 100.0;

    double size = cios_risk_position_size(&cfg, equity, price);
    assert(size == 0.0);
}

int main(void) {
    test_position_sizing_deterministic();
    test_position_sizing_min_order();
    test_position_sizing_zero_equity();
    printf("All risk module tests passed.\n");
    return 0;
}
