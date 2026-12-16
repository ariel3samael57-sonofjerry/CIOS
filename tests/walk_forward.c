#include <stdbool.h>
bool walk_forward_stability(int* params, int n) {
  for (int i = 1; i < n; i++) if (params[i] != params[0]) return false;
  return n > 0;
}
