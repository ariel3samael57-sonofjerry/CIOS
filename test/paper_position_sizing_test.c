#include <assert.h>
#include "paper_position_sizing.h"

int main(void) {
    /* test max drawdown cap */
    double equity = 10000.0;
    double risk = 0.02;
    double max_dd = 0.10;
    double size = paper_position_size(equity, risk, max_dd);
    assert(size <= equity * max_dd);
    assert(size > 0.0);
    return 0;
}
