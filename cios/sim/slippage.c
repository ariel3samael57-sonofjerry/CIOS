#include <stdint.h>
#include <stddef.h>

typedef struct {
    double base_price;
    double impact_bps;
    double vol_bps;
} SlippageModel;

static double clamp(double v, double lo, double hi) {
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}

/*
 * Simulate slippage for a paper trade.
 * Returns the effective execution price.
 *
 * model: slippage parameters
 * qty:   trade quantity (positive for buy, negative for sell)
 *
 * Slippage = base_price * (impact_bps/10000 + vol_bps/10000 * |qty|/1000)
 * Buy:  exec_price = base_price + slippage
 * Sell: exec_price = base_price - slippage
 *
 * Clamped to [base_price * 0.5, base_price * 1.5] to prevent absurd fills.
 */
double cios_sim_slippage(const SlippageModel *model, double qty) {
    if (!model) return 0.0;

    double abs_qty = qty < 0.0 ? -qty : qty;
    double impact = model->impact_bps / 10000.0;
    double vol_component = (model->vol_bps / 10000.0) * (abs_qty / 1000.0);
    double total_slip = model->base_price * (impact + vol_component);

    double exec_price;
    if (qty >= 0.0) {
        exec_price = model->base_price + total_slip;
    } else {
        exec_price = model->base_price - total_slip;
    }

    double lo = model->base_price * 0.5;
    double hi = model->base_price * 1.5;
    return clamp(exec_price, lo, hi);
}
