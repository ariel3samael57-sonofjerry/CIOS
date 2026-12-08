#include <assert.h>
#include "../src/strategy/ema_align.h"

static void test_multi_tf_align(void) {
    int tf1[3] = {1,1,1};
    int tf2[3] = {1,1,0};
    assert(ema_align_filter(tf1, 3) == 1);
    assert(ema_align_filter(tf2, 3) == 0);
}

int main(void) {
    test_multi_tf_align();
    return 0;
}
