#include <stdint.h>

double paper_vwap_slip(double qty, double px, double vol, double k) {
    if (vol <= 0.0 || qty <= 0.0) return px;
    double impact = (qty / vol) * k;
    if (impact > 0.05) impact = 0.05;
    return px * (1.0 + impact);
}
