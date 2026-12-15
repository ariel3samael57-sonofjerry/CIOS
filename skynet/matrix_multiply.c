#include <stdint.h>

void matrix_multiply(const int32_t *a, const int32_t *b, int32_t *c, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int32_t sum = 0;
            for (int k = 0; k < n; k++) {
                sum += a[i * n + k] * b[k * n + j];
            }
            c[i * n + j] = sum;
        }
    }
}

int test_matrix_multiply(void) {
    int32_t a[4] = {1, 2, 3, 4};
    int32_t b[4] = {5, 6, 7, 8};
    int32_t c[4] = {0};
    matrix_multiply(a, b, c, 2);
    return (c[0] == 19 && c[1] == 22 && c[2] == 43 && c[3] == 50) ? 0 : 1;
}
void matrix_multiply(const double *a, const double *b, double *c, int n) {
    for(int i=0; i<n; i++) {
        for(int j=0; j<n; j++) {
            double sum=0.0;
            for(int k=0; k<n; k++) {
                sum += a[i*n+k]*b[k*n+j];
            }
            c[i*n+j]=sum;
        }
    }
}
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int rows;
    int cols;
    double *data;
} Matrix;

Matrix* create_matrix(int rows, int cols) {
    Matrix *m = malloc(sizeof(Matrix));
    m->rows = rows;
    m->cols = cols;
    m->data = malloc(rows * cols * sizeof(double));
    return m;
}

void free_matrix(Matrix *m) {
    free(m->data);
    free(m);
}

void matrix_multiply(Matrix *A, Matrix *B, Matrix *C) {
    if (A->cols != B->rows) {
        fprintf(stderr, "Incompatible dimensions for multiplication\n");
        exit(1);
    }
    for (int i = 0; i < A->rows; i++) {
        for (int j = 0; j < B->cols; j++) {
            C->data[i * C->cols + j] = 0;
            for (int k = 0; k < A->cols; k++) {
                C->data[i * C->cols + j] += A->data[i * A->cols + k] * B->data[k * B->cols + j];
            }
        }
    }
}

int main() {
    Matrix *A = create_matrix(2, 3);
    Matrix *B = create_matrix(3, 2);
    Matrix *C = create_matrix(2, 2);

    // Initialize matrices A and B with some values
    A->data[0] = 1; A->data[1] = 2; A->data[2] = 3;
    A->data[3] = 4; A->data[4] = 5; A->data[5] = 6;
    B->data[0] = 7; B->data[1] = 8;
    B->data[2] = 9; B->data[3] = 10;
    B->data[4] = 11; B->data[5] = 12;

    matrix_multiply(A, B, C);

    // Print the result matrix C
    for (int i = 0; i < C->rows; i++) {
        for (int j = 0; j < C->cols; j++) {
            printf("%f ", C->data[i * C->cols + j]);
        }
        printf("\n");
    }

    free_matrix(A);
    free_matrix(B);
    free_matrix(C);

    return 0;
}
