#include <assert.h>
static int test_paper_slippage(void) {
    double price = 100.0;
    double slip = 0.01;
    double res = price * (1.0 + slip);
    assert(res == 101.0);
    return 0;
}
int main(void) { return test_paper_slippage(); }
