#include <stddef.h>
void conv2d(const float *in, const float *k, float *out,
            size_t ih, size_t iw, size_t kh, size_t kw) {
    for (size_t y = 0; y < ih - kh + 1; ++y)
        for (size_t x = 0; x < iw - kw + 1; ++x) {
            float s = 0.0f;
            for (size_t ky = 0; ky < kh; ++ky)
                for (size_t kx = 0; kx < kw; ++kx)
                    s += in[(y+ky)*iw + (x+kx)] * k[ky*kw + kx];
            out[y*(iw-kw+1) + x] = s;
        }
}
