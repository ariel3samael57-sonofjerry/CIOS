#include <assert.h>
static int imbalance_signal(int bids, int asks) { return bids > asks ? 1 : -1; }
int main(void) {
    assert(imbalance_signal(10, 5) == 1);
    assert(imbalance_signal(3, 8) == -1);
    return 0;
}
