#include <assert.h>
#include <stddef.h>

extern void pareto_front_extract(const double *objs, size_t n, size_t m, int *front);

static void test_pareto_basic(void) {
    double objs[6] = {1.0, 2.0, 2.0, 1.0, 3.0, 3.0};
    int front[3] = {0};
    pareto_front_extract(objs, 3, 2, front);
    assert(front[0] && front[1] && !front[2]);
}

int main(void) {
    test_pareto_basic();
    return 0;
}
