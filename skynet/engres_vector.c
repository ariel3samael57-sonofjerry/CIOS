#include "bytecode.h"

static int engres_vec_add(uint64_t *dst, const uint64_t *a, const uint64_t *b, size_t n) {
    for (size_t i = 0; i < n; i++) dst[i] = a[i] + b[i];
    return 0;
}

int bytecode_step_vector(struct bc_state *s, enum bc_op op) {
    if (op == BC_ENGRES) return engres_vec_add(s->vec, s->vec_a, s->vec_b, s->vec_len);
    return -1;
}
