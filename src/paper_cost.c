#include <stdint.h>

double cios_paper_cost(double notional, uint8_t slip_tier) {
    static const double tiers[4] = {0.0005, 0.0015, 0.0035, 0.01};
    if (slip_tier > 3) slip_tier = 3;
    double slip = tiers[slip_tier];
    double fee = notional * 0.0002;
    return notional * slip + fee;
}
