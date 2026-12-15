#include <assert.h>

static int session_overlap_volume_filter(int a, int b) {
    return (a > 0 && b > 0) ? a + b : 0;
}

int main(void) {
    assert(session_overlap_volume_filter(10, 20) == 30);
    assert(session_overlap_volume_filter(0, 5) == 0);
    assert(session_overlap_volume_filter(-1, 5) == 0);
    return 0;
}
