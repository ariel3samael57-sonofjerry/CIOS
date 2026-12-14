#include <assert.h>
#include "krakenbot.h"

static void test_imbalance_signal(void) {
    order_book_t book = {.bids = {{100, 5}}, .asks = {{101, 3}}};
    double imb = krakenbot_imbalance(&book);
    assert(imb > 0.2 && imb < 0.4);
}

int main(void) {
    test_imbalance_signal();
    return 0;
}
