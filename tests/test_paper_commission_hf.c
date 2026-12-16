#include <assert.h>
static double paper_commission(double notional, int trades) {
    return notional * 0.0002 * trades;
}
int main(void) {
    assert(paper_commission(100000.0, 500) == 10000.0);
    assert(paper_commission(50000.0, 1000) == 10000.0);
    return 0;
}
