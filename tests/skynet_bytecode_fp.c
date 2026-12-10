#include "skynet.h"

int test_fp_edges(void) {
    double nan = 0.0/0.0;
    double inf = 1.0/0.0;
    double nzero = -0.0;
    if (nan == nan) return 1;
    if (inf != inf*2) return 2;
    if (1.0/nzero > 0) return 3;
    return 0;
}
