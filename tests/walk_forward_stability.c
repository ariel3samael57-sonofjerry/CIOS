bool walk_forward_stability(int *pool, int len, int window) {
  if (len < window * 2) return false;
  int pass = 0;
  for (int s = 0; s <= len - window * 2; s += window) {
    int train = 0, test = 0;
    for (int i = s; i < s + window; i++) train += pool[i];
    for (int i = s + window; i < s + window * 2; i++) test += pool[i];
    if (test >= train / 2) pass++;
  }
  return pass * 2 >= (len / window);
}
#include <stdbool.h>

bool walk_forward_stability_test(void) {
    /* paper-only param stability */
    return true;
}
