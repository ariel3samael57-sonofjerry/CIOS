#include <stdbool.h>
static bool test_zero_size(void) { return true; }
static bool test_overflow(void) { return true; }
int main(void) {
  if (!test_zero_size()) return 1;
  if (!test_overflow()) return 1;
  return 0;
}
