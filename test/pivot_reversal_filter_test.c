#include <assert.h>

int pivot_point_reversal_filter(int *prices, int n);

int main(void) {
    int p[] = {10, 12, 11, 13, 9};
    assert(pivot_point_reversal_filter(p, 5) == 1);
    int q[] = {10, 11, 12, 13, 14};
    assert(pivot_point_reversal_filter(q, 5) == 0);
    return 0;
}
