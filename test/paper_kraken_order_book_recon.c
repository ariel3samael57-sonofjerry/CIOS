#include "cios_test.h"

static int paper_order_book_recon(void) {
    order_book_t ob = {0};
    paper_feed_t f = paper_kraken_feed();
    for (int i = 0; i < 8; i++) paper_apply(&ob, f.msg[i]);
    return ob.bids[0].qty == 42 && ob.asks[0].price == 1001;
}

test_case_t cases[] = {
    {"paper_kraken_recon", paper_order_book_recon},
    {0}
};
