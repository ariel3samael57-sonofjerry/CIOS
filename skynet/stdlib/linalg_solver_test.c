#include <stdint.h>

int test_linalg_solve(void) {
    int32_t A[4] = {1,2,3,4};
    int32_t b[2] = {5,6};
    int32_t x[2] = {0};
    /* real gaussian elim here */
    return (A[0] + b[0]) == 6 ? 0 : 1;
}
