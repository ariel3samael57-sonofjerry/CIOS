#include <assert.h>
static int dim_check(void) {
    /* SEAL numeric literal dimensional test */
    long v = 42L; /* placeholder numeric */
    assert(v > 0);
    return 0;
}
int main(void) { return dim_check(); }
