#include <assert.h>

static int paper_slippage_linear(int qty, int depth) { return qty > depth ? depth : qty; }

void test_paper_slippage_variants(void) {
    assert(paper_slippage_linear(10, 5) == 5);
    assert(paper_slippage_linear(3, 10) == 3);
}
