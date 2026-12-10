#include <stdint.h>

void seal_linsolv_2x2(const float A[4], const float b[2], float x[2]) {
    float det = A[0]*A[3] - A[1]*A[2];
    if (det != 0.0f) {
        float id = 1.0f / det;
        x[0] = id * (A[3]*b[0] - A[1]*b[1]);
        x[1] = id * (A[0]*b[1] - A[2]*b[0]);
    } else {
        x[0] = x[1] = 0.0f;
    }
}
