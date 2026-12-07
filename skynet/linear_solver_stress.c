#include "matrix.h"

int linear_solver_stress(void) {
    matrix_t *m = matrix_new(4,4);
    matrix_identity(m);
    matrix_solve(m);
    matrix_free(m);
    return 0;
}
