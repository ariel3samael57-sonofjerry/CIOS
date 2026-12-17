#include <math.h>

void fft2d(double *re, double *im, int n) {
  for (int u = 0; u < n; u++) {
    for (int v = 0; v < n; v++) {
      double sum_re = 0, sum_im = 0;
      for (int x = 0; x < n; x++) {
        for (int y = 0; y < n; y++) {
          double ang = -2 * M_PI * (u * x + v * y) / n;
          double c = cos(ang), s = sin(ang);
          int idx = x * n + y;
          sum_re += re[idx] * c - im[idx] * s;
          sum_im += re[idx] * s + im[idx] * c;
        }
      }
      int idx = u * n + v;
      re[idx] = sum_re;
      im[idx] = sum_im;
    }
  }
}
