#include <stdint.h>

double paper_funding_fee_cap(double notional, double rate) {
    const double cap = 0.005;
    if (rate > cap) rate = cap;
    if (rate < -cap) rate = -cap;
    return notional * rate;
}
