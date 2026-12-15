#include <stdint.h>

void step(float *s, const float *m, int n) {
    for (int i = 0; i < n; i++) {
        float t = 0.0f;
        for (int j = 0; j < n; j++) t += m[i*n+j] * s[j];
        s[i] = t;
    }
}
