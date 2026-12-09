#include <assert.h>

static int mtf_momentum(int *tf1, int *tf2, int n) {
    int sum = 0;
    for (int i = 0; i < n; i++) sum += tf1[i] - tf2[i];
    return sum > 0;
}

int main(void) {
    int a[3] = {1,2,3};
    int b[3] = {0,1,2};
    assert(mtf_momentum(a, b, 3) == 1);
    return 0;
}
