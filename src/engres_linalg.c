#include <stdint.h>

typedef struct { float x, y, z; } vec3;
typedef struct { float m[9]; } mat3;

vec3 vec_add(vec3 a, vec3 b) {
    return (vec3){a.x + b.x, a.y + b.y, a.z + b.z};
}

float vec_dot(vec3 a, vec3 b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}

mat3 mat_mul(mat3 a, mat3 b) {
    mat3 r = {0};
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            for (int k = 0; k < 3; k++)
                r.m[i*3+j] += a.m[i*3+k] * b.m[k*3+j];
    return r;
}
