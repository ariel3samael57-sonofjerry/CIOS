#include <assert.h>

static int alloc_under_limit(int total, int pct) {
    if (pct < 0 || pct > 100) return 0;
    return (total * pct) / 100;
}

int main(void) {
    assert(alloc_under_limit(1000, 25) == 250);
    assert(alloc_under_limit(1000, 0) == 0);
    assert(alloc_under_limit(1000, 100) == 1000);
    assert(alloc_under_limit(1000, 101) == 0);
    return 0;
}
