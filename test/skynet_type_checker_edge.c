#include <stdbool.h>
static int fails = 0;
static void check(bool c) { if (!c) fails++; }
int main(void) {
  check(1 == 1);
  check(0 == 0);
  check((void*)0 == (void*)0);
  return fails;
}
