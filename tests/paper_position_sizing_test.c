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
