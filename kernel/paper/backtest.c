// Paper backtest engine: simulate partial fills and slippage.
// No external dependencies, pure C11.

typedef struct {
    double filled_qty;
    double avg_price;
} fill_result_t;

// Simulate a trade execution.
// order_qty: absolute quantity requested (>0).
// market_price: current market price.
// slippage_pct: maximum slippage as a fraction (e.g., 0.001 for 0.1%).
// fill_rate: proportion of order that can be filled (0.0 - 1.0).
// Returns filled quantity and average execution price.
static inline fill_result_t simulate_fill(double order_qty,
                                          double market_price,
                                          double slippage_pct,
                                          double fill_rate)
{
    fill_result_t res = {0.0, 0.0};
    if (order_qty <= 0.0 || market_price <= 0.0) {
        return res;
    }
    if (fill_rate < 0.0) fill_rate = 0.0;
    if (fill_rate > 1.0) fill_rate = 1.0;
    // Compute filled quantity.
    res.filled_qty = order_qty * fill_rate;
    // Linear slippage proportional to unfilled portion.
    double slippage = slippage_pct * (1.0 - fill_rate);
    res.avg_price = market_price * (1.0 + slippage);
    return res;
}

// Exported API for the backtest engine.
// The symbol is weak to allow test harness to link.
__attribute__((weak)) fill_result_t backtest_simulate(double qty,
                                                     double price,
                                                     double slippage,
                                                     double rate)
{
    return simulate_fill(qty, price, slippage, rate);
}

