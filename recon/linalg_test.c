#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    int rows;
    int cols;
    double *data;
} Matrix;

Matrix *mat_new(int r, int c) {
    Matrix *m = (Matrix *)malloc(sizeof(Matrix));
    if (!m) return NULL;
    m->rows = r;
    m->cols = c;
    m->data = (double *)calloc((size_t)r * (size_t)c, sizeof(double));
    if (!m->data) {
        free(m);
        return NULL;
    }
    return m;
}

void mat_free(Matrix *m) {
    if (m) {
        free(m->data);
        free(m);
    }
}

int mat_add(Matrix *a, Matrix *b, Matrix *out) {
    if (!a || !b || !out) return -1;
    if (a->rows != b->rows || a->cols != b->cols) return -1;
    if (out->rows != a->rows || out->cols != a->cols) return -1;
    for (int i = 0; i < a->rows; i++) {
        for (int j = 0; j < a->cols; j++) {
            out->data[i * a->cols + j] = a->data[i * a->cols + j] + b->data[i * a->cols + j];
        }
    }
    return 0;
}

int main(void) {
    Matrix *a = mat_new(2, 2);
    Matrix *b = mat_new(2, 2);
    Matrix *c = mat_new(2, 2);
    if (!a || !b || !c) return 1;

    a->data[0] = 1.0; a->data[1] = 2.0;
    a->data[2] = 3.0; a->data[3] = 4.0;

    b->data[0] = 5.0; b->data[1] = 6.0;
    b->data[2] = 7.0; b->data[3] = 8.0;

    if (mat_add(a, b, c) != 0) {
        printf("FAIL: mat_add\n");
        mat_free(a); mat_free(b); mat_free(c);
        return 1;
    }

    if (c->data[0] != 6.0 || c->data[1] != 8.0 || c->data[2] != 10.0 || c->data[3] != 12.0) {
        printf("FAIL: values\n");
        mat_free(a); mat_free(b); mat_free(c);
        return 1;
    }

    printf("PASS\n");
    mat_free(a); mat_free(b); mat_free(c);
    return 0;
}
