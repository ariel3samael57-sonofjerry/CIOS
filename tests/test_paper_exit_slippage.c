#include <assert.h>

static int exit_under_slippage(int pos, int slip_bps) {
    if (slip_bps < 0) slip_bps = 0;
    return pos - (pos * slip_bps / 10000);
}

int main(void) {
    assert(exit_under_slippage(1000, 50) == 995);
    assert(exit_under_slippage(1000, 0) == 1000);
    assert(exit_under_slippage(500, 100) == 495);
    return 0;
}
