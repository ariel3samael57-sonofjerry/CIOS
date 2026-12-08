#include <assert.h>

static long position_size(long equity, long leverage, long cap) {
    long s = equity * leverage;
    return s > cap ? cap : s;
}

int main(void) {
    assert(position_size(1000, 5, 4000) == 4000);
    assert(position_size(1000, 3, 4000) == 3000);
    assert(position_size(1000, 10, 4000) == 4000);
    assert(position_size(500, 2, 2000) == 1000);
    return 0;
}
