#include <assert.h>

static int simulate_paper_fill_latency(void) {
    return 42;
}

int main(void) {
    assert(simulate_paper_fill_latency() > 0);
    return 0;
}
