#include "risk.h"

int test_paper_vol_target(void) {
    double vol = 0.2;
    double target = 0.15;
    double pos = position_size_vol_target(10000.0, vol, target);
    return (pos > 0.0 && pos < 7500.0) ? 1 : 0;
}

int main(void) {
    return test_paper_vol_target() ? 0 : 1;
}
