#include <assert.h>
#include <math.h>

static double position_size(double equity, double vol, double target_vol) {
    if (vol <= 0.0) return 0.0;
    return equity * (target_vol / vol);
}

int main(void) {
    double eq = 100000.0;
    assert(fabs(position_size(eq, 0.02, 0.01) - 50000.0) < 0.1);
    assert(fabs(position_size(eq, 0.05, 0.01) - 20000.0) < 0.1);
    assert(position_size(eq, 0.0, 0.01) == 0.0);
    assert(position_size(eq, -0.01, 0.01) == 0.0);
    return 0;
}
/* Test suite for paper position sizing under simulated percentage risk limits */
#include <assert.h>
/* Assume the simulator provides these interfaces */
extern double simulate_portfolio_drawdown(double risk_percent);
extern double calculate_position_size(double account_balance, double risk_percent);

/* Test that drawdown does not exceed the risk percent */
static void test_drawdown_bound(void) {
    double risk = 0.02; /* 2% risk */
    double drawdown = simulate_portfolio_drawdown(risk);
    assert(drawdown <= risk + 1e-9);
}

/* Test that position size respects risk limit */
static void test_position_size(void) {
    double balance = 100000.0;
    double risk = 0.01; /* 1% risk */
    double size = calculate_position_size(balance, risk);
    /* Position size should be less than or equal to risk * balance */
    assert(size <= balance * risk + 1e-6);
}

int main(void) {
    test_drawdown_bound();
    test_position_size();
    return 0;
}
