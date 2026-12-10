#include <stdint.h>

typedef struct { float m[4][4]; } mat4;

void mat4_mul(mat4 *r, const mat4 *a, const mat4 *b) {
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) {
            r->m[i][j] = 0.0f;
            for (int k = 0; k < 4; k++)
                r->m[i][j] += a->m[i][k] * b->m[k][j];
        }
}
