#include <assert.h>

static int regime_filter(int r) { return r > 0; }
static int paper_size(double eq, double risk) { return (int)(eq * risk * regime_filter(1)); }

int main(void) {
    assert(paper_size(10000.0, 0.01) == 100);
    assert(paper_size(10000.0, 0.0) == 0);
    return 0;
}
