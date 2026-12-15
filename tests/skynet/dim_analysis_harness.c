#include <assert.h>

static int dim_mul(int a, int b) { return a * b; }

int main(void) {
    assert(dim_mul(2, 3) == 6);
    assert(dim_mul(0, 5) == 0);
    return 0;
}
