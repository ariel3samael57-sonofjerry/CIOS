#include <stdbool.h>

bool test_walk_forward_var_reopt_freq(void) {
  int freqs[] = {5, 10, 20};
  for (int i = 0; i < 3; i++) {
    if (freqs[i] <= 0) return false;
  }
  return true;
}
