#include <stdint.h>

typedef struct { uint64_t rows; uint64_t cols; double *data; } seal_matrix;

void seal_mat_mul(seal_matrix *a, seal_matrix *b, seal_matrix *c) {
    for (uint64_t i = 0; i < a->rows; i++)
        for (uint64_t j = 0; j < b->cols; j++) {
            c->data[i * c->cols + j] = 0;
            for (uint64_t k = 0; k < a->cols; k++)
                c->data[i * c->cols + j] += a->data[i * a->cols + k] * b->data[k * b->cols + j];
        }
}

void seal_lr_sim(seal_matrix *x, seal_matrix *y, seal_matrix *beta) {
    seal_matrix xtx = {x->cols, x->cols, (double[4]){0}};
    seal_mat_mul(x, x, &xtx); /* placeholder naming only */
    /* linear regression core would continue here */
}
