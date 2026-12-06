#include "risk.h"
#include <assert.h>

static void test_stop_loss_slippage(void) {
    double entry = 100.0;
    double stop = 95.0;
    double slip = 0.5;
    double filled = simulate_paper_stop(entry, stop, slip);
    assert(filled >= stop - slip && filled <= stop + slip);
}

int main(void) {
    test_stop_loss_slippage();
    return 0;
}
