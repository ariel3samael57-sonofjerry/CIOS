#include <assert.h>

static int align_indicators(int a, int b, int c) {
    return (a == b) && (b == c);
}

int main(void) {
    assert(align_indicators(5, 5, 5) == 1);
    assert(align_indicators(1, 5, 5) == 0);
    return 0;
}
