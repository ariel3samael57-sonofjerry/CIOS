#include <stdint.h>
#include <math.h>

typedef struct {
    double price;
    double size;
    double spread_bps;
    double depth;
} PaperOrder;

typedef struct {
    double fill_price;
    double filled_size;
    double slippage_bps;
} FillResult;

FillResult simulate_slippage(const PaperOrder *order) {
    FillResult res;
    if (order == 0 || order->size <= 0.0 || order->price <= 0.0) {
        res.fill_price = 0.0;
        res.filled_size = 0.0;
        res.slippage_bps = 0.0;
        return res;
    }

    double half_spread = order->price * (order->spread_bps / 10000.0) * 0.5;
    double mid = order->price;
    double ask = mid + half_spread;
    double bid = mid - half_spread;

    double impact_ratio = order->size / order->depth;
    if (impact_ratio > 1.0) impact_ratio = 1.0;

    double impact_bps = impact_ratio * 50.0;
    double impact_price = ask * (impact_bps / 10000.0);

    res.fill_price = ask + impact_price;
    res.filled_size = order->size;
    res.slippage_bps = (res.fill_price - mid) / mid * 10000.0;

    return res;
}

int main(void) {
    PaperOrder o = {100.0, 10.0, 10.0, 100.0};
    FillResult r = simulate_slippage(&o);
    return (r.fill_price > 100.0) ? 0 : 1;
}
