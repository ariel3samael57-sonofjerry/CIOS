#include "test_framework.h"
#include "risk/position_sizing.h"
#include "risk/volatility.h"

static void test_position_sizing_fixed_fractional(void) {
    struct risk_params params = {
        .account_equity = 1000000,
        .risk_per_trade_bps = 100,
        .max_leverage = 10,
    };
    struct position_size result = risk_calc_position_size(&params, 50000, 51000);
    ASSERT_EQ(result.size, 2000);
    ASSERT_EQ(result.notional, 100000000);
}

static void test_position_sizing_volatility_adjusted_atr(void) {
    struct risk_params params = {
        .account_equity = 1000000,
        .risk_per_trade_bps = 100,
        .max_leverage = 10,
        .volatility_lookback = 14,
    };
    uint64_t atr = 500;
    struct position_size result = risk_calc_position_size_vol_adjusted(&params, 50000, 51000, atr);
    uint64_t expected_size = (params.account_equity * params.risk_per_trade_bps / 10000) / (atr * 2);
    ASSERT_EQ(result.size, expected_size);
    ASSERT_LE(result.notional, params.account_equity * params.max_leverage);
}

static void test_position_sizing_volatility_adjusted_stddev(void) {
    struct risk_params params = {
        .account_equity = 500000,
        .risk_per_trade_bps = 200,
        .max_leverage = 5,
        .volatility_lookback = 20,
    };
    uint64_t stddev = 1200;
    struct position_size result = risk_calc_position_size_vol_adjusted(&params, 100000, 102000, stddev);
    uint64_t risk_amount = params.account_equity * params.risk_per_trade_bps / 10000;
    uint64_t stop_distance = 2000;
    uint64_t vol_adjusted_stop = stop_distance > stddev * 2 ? stop_distance : stddev * 2;
    uint64_t expected_size = risk_amount / vol_adjusted_stop;
    ASSERT_EQ(result.size, expected_size);
}

static void test_position_sizing_respects_max_leverage(void) {
    struct risk_params params = {
        .account_equity = 100000,
        .risk_per_trade_bps = 500,
        .max_leverage = 3,
    };
    struct position_size result = risk_calc_position_size(&params, 1000, 1100);
    uint64_t max_notional = params.account_equity * params.max_leverage;
    ASSERT_LE(result.notional, max_notional);
}

static void test_position_sizing_zero_volatility_fallback(void) {
    struct risk_params params = {
        .account_equity = 1000000,
        .risk_per_trade_bps = 100,
        .max_leverage = 10,
    };
    struct position_size result = risk_calc_position_size_vol_adjusted(&params, 50000, 51000, 0);
    struct position_size fallback = risk_calc_position_size(&params, 50000, 51000);
    ASSERT_EQ(result.size, fallback.size);
}

static void test_position_sizing_min_size_enforced(void) {
    struct risk_params params = {
        .account_equity = 1000,
        .risk_per_trade_bps = 10,
        .max_leverage = 10,
        .min_position_size = 1,
    };
    uint64_t atr = 10000;
    struct position_size result = risk_calc_position_size_vol_adjusted(&params, 50000, 51000, atr);
    ASSERT_GE(result.size, params.min_position_size);
}

static void test_position_sizing_kelly_criterion(void) {
    struct risk_params params = {
        .account_equity = 1000000,
        .win_rate_bps = 5500,
        .avg_win_loss_ratio = 200,
        .max_leverage = 10,
    };
    struct position_size result = risk_calc_position_size_kelly(&params, 50000, 51000);
    uint64_t kelly_fraction = (params.win_rate_bps * params.avg_win_loss_ratio - (10000 - params.win_rate_bps) * 100) / (params.avg_win_loss_ratio * 10000);
    uint64_t half_kelly = kelly_fraction / 2;
    uint64_t expected_size = (params.account_equity * half_kelly / 10000) / 1000;
    ASSERT_EQ(result.size, expected_size);
}

TEST_SUITE(risk_position_sizing) {
    TEST_CASE(test_position_sizing_fixed_fractional);
    TEST_CASE(test_position_sizing_volatility_adjusted_atr);
    TEST_CASE(test_position_sizing_volatility_adjusted_stddev);
    TEST_CASE(test_position_sizing_respects_max_leverage);
    TEST_CASE(test_position_sizing_zero_volatility_fallback);
    TEST_CASE(test_position_sizing_min_size_enforced);
    TEST_CASE(test_position_sizing_kelly_criterion);
}
