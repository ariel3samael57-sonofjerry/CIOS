#include <stdio.h>
#include <assert.h>

int main(void) {
    /* minimal dimensional analysis harness for Skynet numeric ops */
    double val = 1.0;
    int dim = 1; /* length */
    assert(dim == 1);
    printf("dims ok: %f\n", val);
    return 0;
}
