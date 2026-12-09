#include "cios_test.h"

static int test_mtf_aggregate(void) {
    int sigs[3] = {1, 0, -1};
    int res = mtf_aggregate(sigs, 3);
    return res == 0 ? 0 : -1;
}

int main(void) {
    return cios_run_test(test_mtf_aggregate);
}
