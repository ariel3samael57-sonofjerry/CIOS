#include <assert.h>

static int embargo_ok(int start, int embargo, int train_end) {
    return train_end + embargo <= start;
}

int main(void) {
    assert(embargo_ok(100, 5, 90));
    assert(!embargo_ok(94, 5, 90));
    assert(embargo_ok(0, 0, -1));
    return 0;
}
