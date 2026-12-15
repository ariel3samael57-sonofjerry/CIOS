#ifndef SEAL_MAT3_H
#define SEAL_MAT3_H

typedef struct { float m[3][3]; } mat3;

static inline mat3 mat3_mul(mat3 a, mat3 b) {
    mat3 r = {{0}};
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            for (int k = 0; k < 3; k++)
                r.m[i][j] += a.m[i][k] * b.m[k][j];
    return r;
}

#endif
