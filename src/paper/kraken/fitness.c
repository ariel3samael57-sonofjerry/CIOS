#include <stdio.h>
void ascii_heatmap(const double *f, int w, int h) {
  for (int y = 0; y < h; y++) {
    for (int x = 0; x < w; x++) {
      putchar(f[y*w+x] > 0.5 ? '#' : '.');
    }
    putchar('\n');
  }
}
