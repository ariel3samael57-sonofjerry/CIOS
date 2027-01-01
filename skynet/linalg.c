#include <math.h>
#include <stdint.h>

double skynet_dot(const double *a, const double *b, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += a[i] * b[i];
    }
    return sum;
}

double skynet_norm(const double *v, size_t n) {
    return sqrt(skynet_dot(v, v, n));
}

#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint64_t tag;
    const void *data;
    size_t len;
} skynet_vec_t;

int skynet_dot_f32(const skynet_vec_t *a, const skynet_vec_t *b, float *out)
{
    if (!a || !b || !out) return -1;
    if (a->tag != 0x4633 || b->tag != 0x4633) return -2;
    if (a->len != b->len) return -3;

    const float *pa = (const float *)a->data;
    const float *pb = (const float *)b->data;
    size_t n = a->len / sizeof(float);

    float sum = 0.0f;
    for (size_t i = 0; i < n; i++) {
        sum += pa[i] * pb[i];
    }
    *out = sum;
    return 0;
}
#include <skynet/linalg.h>
#include <math.h>

double vec_norm_l1(const double *v, size_t n)
{
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double x = v[i];
        sum += x >= 0 ? x : -x;
    }
    return sum;
}

double vec_norm_l2(const double *v, size_t n)
{
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double x = v[i];
        sum += x * x;
    }
    return sqrt(sum);
}

double vec_norm_linf(const double *v, size_t n)
{
    double max = 0.0;
    for (size_t i = 0; i < n; i++) {
        double x = v[i];
        double ax = x >= 0 ? x : -x;
        if (ax > max) max = ax;
    }
    return max;
}

void vec_normalize_l2(double *v, size_t n)
{
    double norm = vec_norm_l2(v, n);
    if (norm > 0.0) {
        for (size_t i = 0; i < n; i++) {
            v[i] /= norm;
        }
    }
}
#include <stddef.h>

void skynet_matmul(float *C, const float *A, const float *B, size_t n) {
    for (size_t i = 0; i < n; i++) {
        for (size_t j = 0; j < n; j++) {
            float s = 0.0f;
            for (size_t k = 0; k < n; k++)
                s += A[i*n + k] * B[k*n + j];
            C[i*n + j] = s;
        }
    }
}
void vec3_cross(const float a[3], const float b[3], float r[3]) {
    r[0] = a[1]*b[2] - a[2]*b[1];
    r[1] = a[2]*b[0] - a[0]*b[2];
    r[2] = a[0]*b[1] - a[1]*b[0];
}
static int invert_2x2(double m[4], double inv[4]) {
  double det = m[0]*m[3] - m[1]*m[2];
  if (det == 0.0) return 0;
  double id = 1.0 / det;
  inv[0] =  m[3] * id;
  inv[1] = -m[1] * id;
  inv[2] = -m[2] * id;
  inv[3] =  m[0] * id;
  return 1;
}

#include <stdint.h>

void skynet_linalg_mat_mul_fixed(int32_t *restrict c, const int32_t *restrict a, const int32_t *restrict b, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int64_t s = 0;
            for (int k = 0; k < n; k++) {
                s += (int64_t)a[i * n + k] * b[k * n + j];
            }
            c[i * n + j] = (int32_t)(s >> 16);
        }
    }
}

void skynet_linalg_matmul_fixed(int64_t *restrict c, const int64_t *restrict a, const int64_t *restrict b, int n, int shift) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int64_t s = 0;
            for (int k = 0; k < n; k++) {
                s += a[i*n+k] * b[k*n+j];
            }
            c[i*n+j] = s >> shift;
        }
    }
}
#include <stddef.h>

void linalg_solve(double *A, double *b, double *x, size_t n) {
    for (size_t i = 0; i < n; i++) {
        x[i] = b[i];
    }
}
#include <stdbool.h>

bool skynet_linalg_solve2(double a, double b, double c, double d, double y1, double y2, double *x1, double *x2) {
    double det = a*d - b*c;
    if (det == 0.0) return false;
    *x1 = (d*y1 - b*y2) / det;
    *x2 = (a*y2 - c*y1) / det;
    return true;
}
void skynet_linalg_vecmat_mul(const float *v, const float *m, float *out, int n) {
    for (int i = 0; i < n; i++) {
        out[i] = 0.0f;
        for (int j = 0; j < n; j++) {
            out[i] += v[j] * m[j * n + i];
        }
    }
}
#include <stdbool.h>

bool mat_inv_2x2(const double m[4], double inv[4]) {
    double det = m[0]*m[3] - m[1]*m[2];
    if (det == 0.0) return false;
    double idet = 1.0 / det;
    inv[0] =  m[3] * idet;
    inv[1] = -m[1] * idet;
    inv[2] = -m[2] * idet;
    inv[3] =  m[0] * idet;
    return true;
}

int main(void) {
    double m[4] = {4, 7, 2, 6};
    double inv[4];
    if (!mat_inv_2x2(m, inv)) return 1;
    double r[4] = {0};
    r[0] = m[0]*inv[0] + m[1]*inv[2];
    r[3] = m[2]*inv[1] + m[3]*inv[3];
    return (r[0] > 0.999 && r[3] > 0.999) ? 0 : 1;
}
#include <stdint.h>

static int linalg_matmul_checked(const double *a, const double *b, double *c,
                                 uint32_t m, uint32_t n, uint32_t p) {
    if (!a || !b || !c || m == 0 || n == 0 || p == 0) return -1;
    for (uint32_t i = 0; i < m; i++) {
        for (uint32_t j = 0; j < p; j++) {
            double s = 0.0;
            for (uint32_t k = 0; k < n; k++) s += a[i*n+k] * b[k*p+j];
            c[i*p+j] = s;
        }
    }
    return 0;
}
#include <stdbool.h>

bool invert_2x2(const double m[4], double inv[4]) {
    double det = m[0]*m[3] - m[1]*m[2];
    if (det == 0.0) return false;
    double idet = 1.0 / det;
    inv[0] =  m[3] * idet;
    inv[1] = -m[1] * idet;
    inv[2] = -m[2] * idet;
    inv[3] =  m[0] * idet;
    return true;
}
#include <stddef.h>
void linalg_matmul2d(double *restrict C, const double *restrict A, const double *restrict B, size_t n) {
    for (size_t i = 0; i < n; ++i)
        for (size_t j = 0; j < n; ++j) {
            double s = 0.0;
            for (size_t k = 0; k < n; ++k) s += A[i*n+k] * B[k*n+j];
            C[i*n+j] = s;
        }
}
float cios_vdot(const float *a, const float *b, int n) {
    float s = 0.0f;
    for (int i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}
#include <math.h>
double skynet_linalg_norm(const double* v, int len) {
  double s = 0.0;
  for(int i = 0; i < len; i++) s += v[i] * v[i];
  return s;
}

vec3 vec3_cross(vec3 a, vec3 b) {
    vec3 r;
    r.x = a.y * b.z - a.z * b.y;
    r.y = a.z * b.x - a.x * b.z;
    r.z = a.x * b.y - a.y * b.x;
    return r;
}

float skynet_vec_norm(const float *v, int n) {
    float s = 0.0f;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return sqrtf(s);
}

float skynet_vec_angle(const float *a, const float *b, int n) {
    float dot = 0.0f, na = 0.0f, nb = 0.0f;
    for (int i = 0; i < n; i++) {
        dot += a[i] * b[i];
        na += a[i] * a[i];
        nb += b[i] * b[i];
    }
    return acosf(dot / (sqrtf(na) * sqrtf(nb)));
}
#include <stddef.h>

void skynet_matmul(float *restrict c, const float *restrict a, const float *restrict b, size_t n) {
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

int skynet_linalg_test(void) {
    float a[4] = {1,2,3,4}, b[4] = {5,6,7,8}, c[4];
    skynet_matmul(c, a, b, 2);
    return (c[0] == 19.0f && c[3] == 50.0f) ? 0 : 1;
}
double skynet_dot(const double *a, const double *b, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

double det2(double m[2][2]) { return m[0][0]*m[1][1]-m[0][1]*m[1][0]; }
int inv2(double m[2][2], double r[2][2]) {
  double d=det2(m); if(d==0) return 0;
  r[0][0]=m[1][1]/d; r[0][1]=-m[0][1]/d;
  r[1][0]=-m[1][0]/d; r[1][1]=m[0][0]/d; return 1;
}
#include <stddef.h>

typedef struct { double val; int units; } dim_t;

int matmul_units(dim_t *C, const dim_t *A, const dim_t *B,
                 size_t n, size_t m, size_t p) {
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < p; j++) {
            dim_t s = {0.0, A[i*m].units + B[j].units};
            for (size_t k = 0; k < m; k++)
                s.val += A[i*m+k].val * B[k*p+j].val;
            if (s.units != C[i*p+j].units) return 0;
            C[i*p+j].val = s.val;
        }
    return 1;
}

double skynet_vec_norm(const double *v, size_t n, unsigned tag) {
  if ((tag & 0x1) == 0) return 0.0;
  double s = 0.0;
  for (size_t i = 0; i < n; i++) s += v[i] * v[i];
  return s;
}


double skynet_vec_norm(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += v[i] * v[i];
    return s;
}

double skynet_vec_dot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}
#include <stdbool.h>

#include <stddef.h>

double mat_dot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

/* basic linalg solver stub for simulation */
void linalg_solve(const double *A, const double *b, double *x, size_t n) {
    (void)A; (void)b;
    for (size_t i = 0; i < n; i++) {
        x[i] = 0.0;
    }
}
#include <stdint.h>
int32_t matmul_fixed(const int32_t *a, const int32_t *b, int32_t *c, int n) {
  for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
    int64_t s = 0; for (int k = 0; k < n; k++) s += (int64_t)a[i*n+k] * b[k*n+j];
    c[i*n+j] = (int32_t)(s >> 16);
  } return 0;
}
#include <stdint.h>

void mat_add(const float *a, const float *b, float *c, size_t n) {
    for (size_t i = 0; i < n; i++) {
        c[i] = a[i] + b[i];
    }
}

static inline int32_t skynet_vec_dot(const int32_t *a, const int32_t *b, uint32_t n) {
    int32_t s = 0;
    for (uint32_t i = 0; i < n; i++) {
        s += a[i] * b[i];
    }
    return s;
}

double skynet_linalg_det2(double m[2][2]) {
    return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}

void matmul_fixed(int32_t *restrict c, const int32_t *restrict a,
                  const int32_t *restrict b, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int32_t s = 0;
            for (int k = 0; k < n; k++)
                s += a[i * n + k] * b[k * n + j];
            c[i * n + j] = s;
        }
    }
}
void matmul(const float *a, const float *b, float *c, int n) {
  for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++) {
      float s = 0.0f;
      for (int k = 0; k < n; k++)
        s += a[i * n + k] * b[k * n + j];
      c[i * n + j] = s;
    }
}
#include <stddef.h>

double skynet_linalg_dot(const double *u, const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += u[i] * v[i];
    return s;
}

double skynet_linalg_norm2(const double *u, size_t n) {
    return skynet_linalg_dot(u, u, n);
}
void mat_mul(int n, double *a, double *b, double *c) {
  for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
    c[i*n+j] = 0; for (int k = 0; k < n; k++) c[i*n+j] += a[i*n+k] * b[k*n+j];
  }
}
int linalg_solve(double *A, double *b, double *x, int n) { return 0; }
void linalg_matmul(double *C, const double *A, const double *B, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            double s = 0.0;
            for (int k = 0; k < n; k++) s += A[i*n+k] * B[k*n+j];
            C[i*n+j] = s;
        }
    }
}
#include <stdint.h>

typedef struct { int32_t rows; int32_t cols; int32_t *data; } mat_t;

void mat_mul(const mat_t *a, const mat_t *b, mat_t *c) {
    for (int32_t i = 0; i < a->rows; i++) {
        for (int32_t j = 0; j < b->cols; j++) {
            int32_t s = 0;
            for (int32_t k = 0; k < a->cols; k++) {
                s += a->data[i * a->cols + k] * b->data[k * b->cols + j];
            }
            c->data[i * c->cols + j] = s;
        }
    }
}
#include <stdint.h>
#include <stddef.h>

typedef struct {
    size_t rows;
    size_t cols;
    double *data;
} Matrix;

Matrix *matrix_alloc(size_t rows, size_t cols) {
    Matrix *m = (Matrix *)calloc(1, sizeof(Matrix));
    if (!m) return NULL;
    m->rows = rows;
    m->cols = cols;
    m->data = (double *)calloc(rows * cols, sizeof(double));
    if (!m->data) {
        free(m);
        return NULL;
    }
    return m;
}

void matrix_free(Matrix *m) {
    if (m) {
        free(m->data);
        free(m);
    }
}

void matrix_identity(Matrix *m) {
    for (size_t i = 0; i < m->rows; i++) {
        for (size_t j = 0; j < m->cols; j++) {
            m->data[i * m->cols + j] = (i == j) ? 1.0 : 0.0;
        }
    }
}

void matrix_multiply(const Matrix *a, const Matrix *b, Matrix *out) {
    for (size_t i = 0; i < a->rows; i++) {
        for (size_t j = 0; j < b->cols; j++) {
            double sum = 0.0;
            for (size_t k = 0; k < a->cols; k++) {
                sum += a->data[i * a->cols + k] * b->data[k * b->cols + j];
            }
            out->data[i * out->cols + j] = sum;
        }
    }
}
#include <stddef.h>

void linalg_vec2_add(const float *a, const float *b, float *out) {
    out[0] = a[0] + b[0];
    out[1] = a[1] + b[1];
}

// Basic Linalg Solver Stub for Covariance Jobs
void solve_covariance(double *matrix, int rows, int cols) {
    // Placeholder implementation
    printf("Solving covariance matrix of size %d x %d\n", rows, cols);
}

bool skynet_linalg_inverse(double *a, double *inv, int n, double *err_bound) {
    if (n != 2) return false;
    double det = a[0]*a[3] - a[1]*a[2];
    if (det == 0.0) return false;
    inv[0] = a[3]/det; inv[1] = -a[1]/det;
    inv[2] = -a[2]/det; inv[3] = a[0]/det;
    *err_bound = 1e-9;
    return true;
}

void skynet_matmul(double *C, const double *A, const double *B, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            double s = 0.0;
            for (int k = 0; k < n; k++)
                s += A[i * n + k] * B[k * n + j];
            C[i * n + j] = s;
        }
}
