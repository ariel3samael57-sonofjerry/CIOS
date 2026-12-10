#include <assert.h>

extern int paper_orderbook_imbalance(int bids, int asks);

int main(void) {
    assert(paper_orderbook_imbalance(10, 5) == 1);
    assert(paper_orderbook_imbalance(5, 10) == -1);
    assert(paper_orderbook_imbalance(7, 7) == 0);
    return 0;
}
