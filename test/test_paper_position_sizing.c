#include <assert.h>
#include "position_sizing.h"

static void test_vol_scaled_risk(void) {
    double vol = 0.02;
    double equity = 100000.0;
    double risk_pct = 0.01;
    double size = position_size(vol, equity, risk_pct);
    assert(size > 0.0 && size < equity);
}

int main(void) {
    test_vol_scaled_risk();
    return 0;
}
