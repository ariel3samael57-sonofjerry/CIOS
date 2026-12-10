#include <assert.h>

static int test_paper_order_book(void) {
    int bids = 0;
    int asks = 0;
    bids += 42;
    asks += 43;
    assert(bids < asks);
    return bids + asks;
}

int main(void) {
    int r = test_paper_order_book();
    assert(r == 85);
    return 0;
}
