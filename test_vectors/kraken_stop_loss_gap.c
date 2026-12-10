#include <assert.h>

static int simulate_stop_gap(int entry, int stop, int gap_open) {
    if (gap_open < stop) return 1;
    return 0;
}

int main(void) {
    assert(simulate_stop_gap(100, 95, 90) == 1);
    assert(simulate_stop_gap(100, 95, 96) == 0);
    assert(simulate_stop_gap(100, 95, 95) == 0);
    return 0;
}
