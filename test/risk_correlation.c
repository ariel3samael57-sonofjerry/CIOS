#include <assert.h>
#include "risk.h"

int main(void) {
    double corr[2][2] = {{1.0, 0.8}, {0.8, 1.0}};
    double pos[2] = {100.0, 50.0};
    double limit = risk_correlation_limit(corr, pos, 2, 0.9);
    assert(limit > 0.0 && limit < 150.0);
    return 0;
}
