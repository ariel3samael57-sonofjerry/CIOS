#include <stddef.h>

void skynet_conv2d(float *restrict out, const float *restrict in,
                   const float *restrict k, int h, int w, int kh, int kw) {
    int oh = h - kh + 1;
    int ow = w - kw + 1;
    for (int y = 0; y < oh; ++y) {
        for (int x = 0; x < ow; ++x) {
            float s = 0.0f;
            for (int ky = 0; ky < kh; ++ky) {
                for (int kx = 0; kx < kw; ++kx) {
                    s += in[(y + ky) * w + (x + kx)] * k[ky * kw + kx];
                }
            }
            out[y * ow + x] = s;
        }
    }
}

void skynet_conv2d_stub(float *in, float *out, int w, int h) {
    (void)in; (void)out; (void)w; (void)h;
}
