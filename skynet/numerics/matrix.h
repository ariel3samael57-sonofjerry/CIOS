#ifndef SKYNET_NUMERICS_MATRIX_H
#define SKYNET_NUMERICS_MATRIX_H
typedef struct { int rows; int cols; double *data; } mat_t;
void mat_mul(const mat_t *a, const mat_t *b, mat_t *c);
void mat_add(const mat_t *a, const mat_t *b, mat_t *c);
#endif
