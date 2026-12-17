#include <stdint.h>

int adx_wfo(float *closes, int n, float *best_th) {
  float best = 0.0f, best_sh = -1.0f;
  for (float th = 10.0f; th <= 40.0f; th += 5.0f) {
    float sh = 0.0f;
    for (int w = 0; w < n - 50; w += 25) {
      int up = 0;
      for (int i = w; i < w + 50 && i < n - 1; i++)
        if (closes[i+1] > closes[i]) up++;
      if ((float)up / 50.0f > th / 100.0f) sh += 0.1f;
    }
    if (sh > best_sh) { best_sh = sh; best = th; }
  }
  *best_th = best;
  return best_sh > 0.0f;
}
