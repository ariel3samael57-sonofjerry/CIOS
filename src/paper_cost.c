#include <stdint.h>

double paper_impact(double ret, double slip, double comm) {
    if (slip < 0) slip = 0;
    if (comm < 0) comm = 0;
    return ret * (1.0 - slip) - comm;
}

double cios_paper_cost(double notional, uint8_t slip_tier) {
    static const double tiers[4] = {0.0005, 0.0015, 0.0035, 0.01};
    if (slip_tier > 3) slip_tier = 3;
    double slip = tiers[slip_tier];
    double fee = notional * 0.0002;
    return notional * slip + fee;
}
