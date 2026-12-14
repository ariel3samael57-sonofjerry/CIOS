#include "skynet.h"

void conv1d(const float *in, float *out, const float *k, int n, int ksz) {
    for (int i = 0; i <= n - ksz; i++) {
        float s = 0.0f;
        for (int j = 0; j < ksz; j++) s += in[i + j] * k[j];
        out[i] = s;
    }
}

int main(void) {
    float in[8] = {1,2,3,4,5,6,7,8};
    float k[3] = {0.5f,1.0f,0.5f};
    float out[6];
    skynet_mat_vec_mul(in, k, out, 6, 3);
    conv1d(in, out, k, 8, 3);
    return 0;
}
