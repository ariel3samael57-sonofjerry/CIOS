#include <assert.h>
#include "kraken_paper.h"

static void test_session_position_sizing(void) {
    session_t s = {.balance=10000.0, .risk_pct=0.02};
    double size = kraken_paper_position_size(&s, 50000.0, 0.01);
    assert(size > 0.0 && size <= 4.0);
}

int main(void) {
    test_session_position_sizing();
    return 0;
}
