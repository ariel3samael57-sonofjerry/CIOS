#include <stddef.h>

void skynet_matmul(const double *a, const double *b, double *c,
                   size_t n, size_t m, size_t p) {
    for (size_t i = 0; i < n; ++i) {
        for (size_t j = 0; j < p; ++j) {
            double s = 0.0;
            for (size_t k = 0; k < m; ++k)
                s += a[i * m + k] * b[k * p + j];
            c[i * p + j] = s;
        }
    }
}
void matmul(double *C, const double *A, const double *B, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            double s = 0.0;
            for (int k = 0; k < n; k++)
                s += A[i * n + k] * B[k * n + j];
            C[i * n + j] = s;
        }
}
void cios_matmul(double *C, const double *A, const double *B, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            double s = 0.0;
            for (int k = 0; k < n; k++) {
                s += A[i*n + k] * B[k*n + j];
            }
            C[i*n + j] = s;
        }
    }
}
#include <stddef.h>

void mat_mul(const float *a, const float *b, float *c, size_t n) {
    for (size_t i = 0; i < n; i++) {
        for (size_t j = 0; j < n; j++) {
            float s = 0.0f;
            for (size_t k = 0; k < n; k++) {
                s += a[i * n + k] * b[k * n + j];
            }
            c[i * n + j] = s;
        }
    }
}

int mat_mul_test(void) {
    float a[4] = {1,2,3,4};
    float b[4] = {5,6,7,8};
    float c[4];
    mat_mul(a, b, c, 2);
    return (c[0]==19.0f && c[1]==22.0f && c[2]==43.0f && c[3]==50.0f) ? 0 : 1;
}
#include <stdint.h>

typedef struct { double v; uint32_t unit; } unit_t;

void matmul_unit(const unit_t *a, const unit_t *b, unit_t *c,
                 size_t n, size_t m, size_t p) {
    for (size_t i = 0; i < n; i++) {
        for (size_t j = 0; j < p; j++) {
            unit_t s = {0.0, 0};
            for (size_t k = 0; k < m; k++) {
                s.v += a[i*m+k].v * b[k*p+j].v;
                s.unit = a[i*m+k].unit | b[k*p+j].unit;
            }
            c[i*p+j] = s;
        }
    }
}
#include <stdbool.h>

void matmul(double *C, const double *A, const double *B, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            double s = 0.0;
            for (int k = 0; k < n; k++)
                s += A[i*n+k] * B[k*n+j];
            C[i*n+j] = s;
        }
}

bool matmul_check(void) {
    double A[4] = {1,2,3,4}, B[4] = {5,6,7,8}, C[4];
    matmul(C, A, B, 2);
    return C[0]==19.0 && C[1]==22.0 && C[2]==43.0 && C[3]==50.0;
}
#include <stdbool.h>
bool matmul_unit(double *c, const double *a, const double *b, int n) {
  if (n <= 0) return false;
  for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++) {
      c[i*n + j] = 0.0;
      for (int k = 0; k < n; k++)
        c[i*n + j] += a[i*n + k] * b[k*n + j];
    }
  return true;
}
#include <stddef.h>

int matmul(double *C, const double *A, const double *B,
           size_t m, size_t n, size_t p) {
    if (m == 0 || n == 0 || p == 0) return -1;
    for (size_t i = 0; i < m; i++) {
        for (size_t j = 0; j < p; j++) {
            double s = 0.0;
            for (size_t k = 0; k < n; k++)
                s += A[i * n + k] * B[k * p + j];
            C[i * p + j] = s;
        }
    }
    return 0;
}
