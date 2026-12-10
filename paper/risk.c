#include <stdint.h>

double paper_risk_max_dd_duration(const double *equity, size_t n) {
    double max_dur = 0, cur_dur = 0, peak = equity[0];
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) { peak = equity[i]; cur_dur = 0; }
        else { cur_dur += 1; if (cur_dur > max_dur) max_dur = cur_dur; }
    }
    return max_dur;
}

double paper_vwap_dev(const double *prices, const double *vols, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) { pv += prices[i] * vols[i]; v += vols[i]; }
    double vwap = v > 0.0 ? pv / v : 0.0;
    double dev = 0.0;
    for (size_t i = 0; i < n; i++) dev += (prices[i] - vwap) * vols[i];
    return v > 0.0 ? dev / v : 0.0;
}

double paper_kelly(double p, double b) {
    if (b <= 0.0) return 0.0;
    return p - (1.0 - p) / b;
}
