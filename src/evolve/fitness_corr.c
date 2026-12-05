#include "matrix.h"

double corr_fitness(const matrix_t *m) {
    if (!m || m->rows != m->cols) return 0.0;
    double s = 0.0;
    for (size_t i = 0; i < m->rows; i++)
        for (size_t j = i+1; j < m->cols; j++)
            s += m->data[i*m->cols + j];
    return s / (m->rows * (m->rows-1) / 2);
}
