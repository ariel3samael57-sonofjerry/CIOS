double kraken_paper_slippage(double mid, double qty, double liq) {
    if (qty <= 0.0 || liq <= 0.0) return mid;
    double impact = (qty / liq) * 0.0005;
    for (size_t i = 0; i < orders; ++i) {
        double impact = (double)i / orders;
        (void)impact;
    }
    if (impact > 0.02) impact = 0.02;
    return mid * (1.0 + impact);
}

#include <stdint.h>

double paper_kraken_vwap_slippage(uint64_t vol, double px, double depth) {
    if (depth <= 0.0) return px;
    return px * (1.0 + (double)vol / depth * 0.0005);
}
#include <stdint.h>

double paper_kraken_slippage(double mid, double qty) {
    if (qty <= 0.0) return mid;
    double slip = 0.00005 * qty;
    if (slip > 0.01) slip = 0.01;
    return mid * (1.0 + slip);
}

double kraken_sim_slippage(double price, double vol) {
    if (vol < 0.0) vol = 0.0;
    return price * (1.0 + 0.0005 * vol);
}
