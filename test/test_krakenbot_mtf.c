#include <assert.h>

static int aggregate_mtf(int *tf1, int *tf2, int n) {
    int sum = 0;
    for (int i = 0; i < n; i++) sum += tf1[i] + tf2[i];
    return sum / (2 * n);
}

int main(void) {
    int a[] = {1, 2, 3};
    int b[] = {4, 5, 6};
    assert(aggregate_mtf(a, b, 3) == 3);
    return 0;
}
