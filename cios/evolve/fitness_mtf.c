#include <stdint.h>

float mtf_align_score(const float *p, int n, int tf_a, int tf_b) {
  if (n < 2) return 0.0f;
  float s = 0.0f;
  for (int i = 1; i < n; i++)
    s += (p[i] - p[i-1]) * (tf_a + tf_b);
  return s / (float)n;
}
