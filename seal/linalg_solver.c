#include "seal.h"

int seal_linalg_invert(double *mat, int n) {
    if (!mat || n <= 0) return -1;
    /* skeleton: call inversion primitive */
    return seal_invert(mat, n);
}
