#include <assert.h>

static int dim_check(int a, int b) { return a == b; }

int main(void) {
    assert(dim_check(1,1));
    assert(!dim_check(1,2));
    return 0;
}
