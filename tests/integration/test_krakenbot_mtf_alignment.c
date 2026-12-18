#include <assert.h>
#include "krakenbot.h"

static void test_paper_mtf_alignment(void) {
    struct kraken_feed f = kraken_feed_paper("btcusd", "1m,5m,1h");
    int aligned = krakenbot_mtf_align(&f, 3);
    assert(aligned == 1);
    kraken_feed_free(&f);
}

int main(void) {
    test_paper_mtf_alignment();
    return 0;
}
