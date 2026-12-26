#include <stddef.h>

double seal_det2(const double m[2][2]) {
    return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}

void seal_adj2(const double m[2][2], double out[2][2]) {
    out[0][0] = m[1][1];
    out[0][1] = -m[0][1];
    out[1][0] = -m[1][0];
    out[1][1] = m[0][0];
}
#include <stdint.h>

void seal_linalg_step(double *state, const double *A, int n) {
    double tmp[16];
    for (int i = 0; i < n; i++) {
        tmp[i] = 0.0;
        for (int j = 0; j < n; j++)
            tmp[i] += A[i * n + j] * state[j];
    }
    for (int i = 0; i < n; i++)
        state[i] = tmp[i];
}
#include <math.h>

typedef struct { float x, y, z; } vec3;

static inline vec3 vec3_rotate_x(vec3 v, float a) {
    float c = cosf(a), s = sinf(a);
    return (vec3){v.x, v.y*c - v.z*s, v.y*s + v.z*c};
}

static inline vec3 vec3_rotate_y(vec3 v, float a) {
    float c = cosf(a), s = sinf(a);
    return (vec3){v.x*c + v.z*s, v.y, -v.x*s + v.z*c};
}

static inline vec3 vec3_rotate_z(vec3 v, float a) {
    float c = cosf(a), s = sinf(a);
    return (vec3){v.x*c - v.y*s, v.x*s + v.y*c, v.z};
}
void matmul_kernel(const float *a, const float *b, float *c, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            for (int k = 0; k < n; k++)
                c[i*n+j] += a[i*n+k] * b[k*n+j];
}
void seal_linalg_transpose(int *dst, const int *src, int r, int c) {
    for (int i = 0; i < r; i++)
        for (int j = 0; j < c; j++)
            dst[j * r + i] = src[i * c + j];
}
typedef struct { float x, y; } vec2;
static inline void step_physics(vec2 *p, vec2 v, float dt) {
    p->x += v.x * dt;
    p->y += v.y * dt;
}
#include <stdint.h>

static inline double det2(const double m[4]) {
    return m[0]*m[3] - m[1]*m[2];
}

int seal_linalg_det(const double *m, int n, double *out) {
    if (n != 2) return -1;
    *out = det2(m);
    return 0;
}

int seal_linalg_inv(const double *m, int n, double *out) {
    if (n != 2) return -1;
    double d = det2(m);
    if (d == 0.0) return -1;
    out[0] =  m[3]/d;
    out[1] = -m[1]/d;
    out[2] = -m[2]/d;
    out[3] =  m[0]/d;
    return 0;
}
void seal_mat2_inverse(const float m[4], float r[4]) {
    float det = m[0]*m[3] - m[1]*m[2];
    if (det == 0.0f) { r[0]=r[1]=r[2]=r[3]=0.0f; return; }
    float id = 1.0f / det;
    r[0] =  m[3] * id;
    r[1] = -m[1] * id;
    r[2] = -m[2] * id;
    r[3] =  m[0] * id;
}
#include <stddef.h>

void vec3_cross(const double a[3], const double b[3], double out[3]) {
    out[0] = a[1] * b[2] - a[2] * b[1];
    out[1] = a[2] * b[0] - a[0] * b[2];
    out[2] = a[0] * b[1] - a[1] * b[0];
}
void seal_matmul(float *restrict c, const float *restrict a, const float *restrict b, int m, int n, int k) {
    for (int i = 0; i < m; i++)
        for (int j = 0; j < n; j++) {
            float s = 0.0f;
            for (int p = 0; p < k; p++) s += a[i * k + p] * b[p * n + j];
            c[i * n + j] = s;
        }
}
void seal_linalg_matmul(const float *a, const float *b, float *c, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            float s = 0.0f;
            for (int k = 0; k < n; k++) s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s;
        }
    }
}
int seal_linalg_solve(double *A, double *b, int n) {
    for (int i = 0; i < n; i++) {
        int piv = i;
        for (int j = i + 1; j < n; j++)
            if (A[j * n + i] > A[piv * n + i]) piv = j;
        if (A[piv * n + i] == 0.0) return -1;
        for (int k = 0; k < n; k++) {
            double t = A[i * n + k]; A[i * n + k] = A[piv * n + k]; A[piv * n + k] = t;
        }
        double t = b[i]; b[i] = b[piv]; b[piv] = t;
        for (int j = i + 1; j < n; j++) {
            double f = A[j * n + i] / A[i * n + i];
            for (int k = i; k < n; k++) A[j * n + k] -= f * A[i * n + k];
            b[j] -= f * b[i];
        }
    }
    for (int i = n - 1; i >= 0; i--) {
        for (int j = i + 1; j < n; j++) b[i] -= A[i * n + j] * b[j];
        b[i] /= A[i * n + i];
    }
    return 0;
}

int seal_linalg_test(void) {
    double A[9] = {2,1,1, 1,3,1, 1,1,4};
    double b[3] = {4,5,6};
    if (seal_linalg_solve(A, b, 3) != 0) return -1;
    if (b[0] != 1.0 || b[1] != 1.0 || b[2] != 1.0) return -1;
    return 0;
}
/* SEAL linear-algebra primitives (host C reference).
 * Job #2665: the old file defined seal_dot twice with two different
 * signatures and could not compile. The sized-vector dot is now
 * seal_vec_dot, and the types live in linalg.h. */
#include <math.h>
#include <stdlib.h>

#include "linalg.h"

double seal_dot(const double *a, const double *b, int n) {
    double sum = 0.0;
    if (!a || !b) return 0.0;
    for (int i = 0; i < n; i++) {
        sum += a[i] * b[i];
    }
    return sum;
}

double seal_norm(const double *a, int n) {
    double sum = 0.0;
    if (!a) return 0.0;
    for (int i = 0; i < n; i++) {
        sum += a[i] * a[i];
    }
    return sqrt(sum);
}

double seal_vec_dot(const seal_vec *a, const seal_vec *b) {
    if (!a || !b || !a->data || !b->data || a->len != b->len || a->len == 0) {
        return 0.0;
    }
    double sum = 0.0;
    for (size_t i = 0; i < a->len; i++) {
        sum += a->data[i] * b->data[i];
    }
    return sum;
}

double seal_vec_norm(const seal_vec *v) {
    if (!v || !v->data || v->len == 0) return 0.0;
    return sqrt(seal_vec_dot(v, v));
}

seal_vec seal_vec_new(size_t len) {
    seal_vec v;
    v.len = len;
    v.data = NULL;
    if (len > 0) {
        v.data = (double *)calloc(len, sizeof(double));
        if (!v.data) v.len = 0;
    }
    return v;
}

seal_mat seal_mat_new(size_t rows, size_t cols) {
    seal_mat m;
    m.rows = rows;
    m.cols = cols;
    m.data = NULL;
    if (rows > 0 && cols > 0 && rows <= ((size_t)-1) / cols) {
        m.data = (double *)calloc(rows * cols, sizeof(double));
    }
    if (!m.data) {
        m.rows = 0;
        m.cols = 0;
    }
    return m;
}

void seal_vec_free(seal_vec *v) {
    if (!v) return;
    free(v->data);
    v->data = NULL;
    v->len = 0;
}

void matmul(int32_t *c, const int32_t *a, const int32_t *b, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int32_t s = 0;
            for (int k = 0; k < n; k++) {
                s += a[i*n+k] * b[k*n+j];
            }
            c[i*n+j] = s;
        }
    }
}

int main(void) {
    int32_t a[4] = {1,2,3,4};
    int32_t b[4] = {5,6,7,8};
    int32_t c[4];
    matmul(c, a, b, 2);
    return c[0] + c[3];
}

void seal_mat_free(seal_mat *m) {
    if (!m) return;
    free(m->data);
    m->data = NULL;
    m->rows = 0;
    m->cols = 0;
}

double seal_linalg_det3(double m[3][3]) {
	return m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1]) -
	       m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0]) +
	       m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]);
}
