#include <seal/numerics/image_processing.h>
#include <seal/numerics/fixed.h>
#include <string.h>

void seal_convolve_3x3(const uint8_t *src, uint8_t *dst,
                       int width, int height, int stride,
                       const int32_t kernel[3][3],
                       int32_t divisor, int32_t bias)
{
    for (int y = 1; y < height - 1; y++) {
        for (int x = 1; x < width - 1; x++) {
            int32_t acc = bias;
            for (int ky = -1; ky <= 1; ky++) {
                for (int kx = -1; kx <= 1; kx++) {
                    int sx = x + kx;
                    int sy = y + ky;
                    acc += (int32_t)src[sy * stride + sx] * kernel[ky + 1][kx + 1];
                }
            }
            if (divisor != 0) {
                acc = (acc + (divisor > 0 ? divisor / 2 : -divisor / 2)) / divisor;
            }
            if (acc < 0) acc = 0;
            if (acc > 255) acc = 255;
            dst[y * stride + x] = (uint8_t)acc;
        }
    }
}

void seal_convolve_5x5(const uint8_t *src, uint8_t *dst,
                       int width, int height, int stride,
                       const int32_t kernel[5][5],
                       int32_t divisor, int32_t bias)
{
    for (int y = 2; y < height - 2; y++) {
        for (int x = 2; x < width - 2; x++) {
            int32_t acc = bias;
            for (int ky = -2; ky <= 2; ky++) {
                for (int kx = -2; kx <= 2; kx++) {
                    int sx = x + kx;
                    int sy = y + ky;
                    acc += (int32_t)src[sy * stride + sx] * kernel[ky + 2][kx + 2];
                }
            }
            if (divisor != 0) {
                acc = (acc + (divisor > 0 ? divisor / 2 : -divisor / 2)) / divisor;
            }
            if (acc < 0) acc = 0;
            if (acc > 255) acc = 255;
            dst[y * stride + x] = (uint8_t)acc;
        }
    }
}

void seal_gaussian_blur_3x3(const uint8_t *src, uint8_t *dst,
                            int width, int height, int stride)
{
    static const int32_t kernel[3][3] = {
        {1, 2, 1},
        {2, 4, 2},
        {1, 2, 1}
    };
    seal_convolve_3x3(src, dst, width, height, stride, kernel, 16, 0);
}

void seal_gaussian_blur_5x5(const uint8_t *src, uint8_t *dst,
                            int width, int height, int stride)
{
    static const int32_t kernel[5][5] = {
        {1,  4,  6,  4, 1},
        {4, 16, 24, 16, 4},
        {6, 24, 36, 24, 6},
        {4, 16, 24, 16, 4},
        {1,  4,  6,  4, 1}
    };
    seal_convolve_5x5(src, dst, width, height, stride, kernel, 256, 0);
}

void seal_sobel_x(const uint8_t *src, uint8_t *dst,
                  int width, int height, int stride)
{
    static const int32_t kernel[3][3] = {
        {-1, 0, 1},
        {-2, 0, 2},
        {-1, 0, 1}
    };
    seal_convolve_3x3(src, dst, width, height, stride, kernel, 1, 128);
}

void seal_sobel_y(const uint8_t *src, uint8_t *dst,
                  int width, int height, int stride)
{
    static const int32_t kernel[3][3] = {
        {-1, -2, -1},
        { 0,  0,  0},
        { 1,  2,  1}
    };
    seal_convolve_3x3(src, dst, width, height, stride, kernel, 1, 128);
}

void seal_laplacian_3x3(const uint8_t *src, uint8_t *dst,
                        int width, int height, int stride)
{
    static const int32_t kernel[3][3] = {
        { 0,  1,  0},
        { 1, -4,  1},
        { 0,  1,  0}
    };
    seal_convolve_3x3(src, dst, width, height, stride, kernel, 1, 128);
}

void seal_sharpen_3x3(const uint8_t *src, uint8_t *dst,
                      int width, int height, int stride)
{
    static const int32_t kernel[3][3] = {
        { 0, -1,  0},
        {-1,  5, -1},
        { 0, -1,  0}
    };
    seal_convolve_3x3(src, dst, width, height, stride, kernel, 1, 0);
}

void seal_box_blur_3x3(const uint8_t *src, uint8_t *dst,
                       int width, int height, int stride)
{
    static const int32_t kernel[3][3] = {
        {1, 1, 1},
        {1, 1, 1},
        {1, 1, 1}
    };
    seal_convolve_3x3(src, dst, width, height, stride, kernel, 9, 0);
}

void seal_emboss_3x3(const uint8_t *src, uint8_t *dst,
                     int width, int height, int stride)
{
    static const int32_t kernel[3][3] = {
        {-2, -1,  0},
        {-1,  1,  1},
        { 0,  1,  2}
    };
    seal_convolve_3x3(src, dst, width, height, stride, kernel, 1, 128);
}
