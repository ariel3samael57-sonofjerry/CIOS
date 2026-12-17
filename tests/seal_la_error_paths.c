#include "seal.h"

int main(void) {
    seal_matrix_t m = {0};
    if (seal_la_inv(&m) != SEAL_ERR_SINGULAR) return 1;
    if (seal_la_det(&m) != SEAL_ERR_DIM) return 2;
    return 0;
}
