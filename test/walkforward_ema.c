#include <stdbool.h>
static inline bool ema_align(int fast, int slow) { return fast > slow; }
int walk_forward_dual_ema(int *p1, int *p2, int n) {
  int pass = 0;
  for (int i = 1; i < n; ++i) if (ema_align(p1[i], p2[i])) ++pass;
  return pass;
}
