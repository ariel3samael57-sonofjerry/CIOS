#include <assert.h>
#include "../risk/position.h"

int main(void) {
    double vol = 0.02;
    double equity = 100000.0;
    double target_risk = 0.01;
    double size = position_size_vol_scaled(equity, vol, target_risk);
    assert(size > 0.0 && size < equity);
    double zero_size = position_size_vol_scaled(equity, 0.0, target_risk);
    assert(zero_size == 0.0);
    return 0;
}
