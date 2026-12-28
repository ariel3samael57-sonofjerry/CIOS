#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t rows;
    uint32_t cols;
    double *data;
} seal_matrix_t;

seal_matrix_t *seal_matrix_alloc(uint32_t rows, uint32_t cols) {
    if (rows == 0 || cols == 0) return NULL;
    
    seal_matrix_t *m = (seal_matrix_t *)malloc(sizeof(seal_matrix_t));
    if (!m) return NULL;

    m->rows = rows;
    m->cols = cols;
    m->data = (double *)malloc(rows * cols * sizeof(double));
    if (!m->data) {
        free(m);
        return NULL;
    }

    for (size_t i = 0; i < rows * cols; i++) {
        m->data[i] = 0.0;
    }

    return m;
}

void seal_matrix_free(seal_matrix_t *m) {
    if (m) {
        if (m->data) free(m->data);
        free(m);
    }
}

uint32_t seal_matrix_rows(const seal_matrix_t *m) {
    return m ? m->rows : 0;
}

uint32_t seal_matrix_cols(const seal_matrix_t *m) {
    return m ? m->cols : 0;
}
