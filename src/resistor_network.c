#include <stdint.h>

void resistor_network_step(float *v, float *i, int n) {
    for (int k = 0; k < n; k++) {
        float dv = (i[k] * 0.01f);
        v[k] += dv;
        i[k] *= 0.99f;
    }
}
