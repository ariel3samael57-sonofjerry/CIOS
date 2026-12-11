#include <stddef.h>

typedef struct { size_t r, c; float *d; } mat;

void mat_mul(mat *a, mat *b, mat *o) {
    for (size_t i = 0; i < a->r; i++)
        for (size_t j = 0; j < b->c; j++) {
            float s = 0;
            for (size_t k = 0; k < a->c; k++)
                s += a->d[i*a->c+k] * b->d[k*b->c+j];
            o->d[i*o->c+j] = s;
        }
}
