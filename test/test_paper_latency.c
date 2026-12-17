#include "paper_order.h"

static int test_latency_model(void) {
    order_t o = { .qty = 100, .price = 50000 };
    uint64_t lat = paper_exec_latency(&o, 1);
    return lat > 0 && lat < 100000 ? 0 : -1;
}

int main(void) {
    return test_latency_model();
}
