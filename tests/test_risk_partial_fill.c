#include <assert.h>

static int simulate_partial_fill(int size, int filled) {
    return (filled > 0 && filled <= size) ? filled : 0;
}

int main(void) {
    assert(simulate_partial_fill(100, 40) == 40);
    assert(simulate_partial_fill(100, 0) == 0);
    assert(simulate_partial_fill(50, 50) == 50);
    return 0;
}
