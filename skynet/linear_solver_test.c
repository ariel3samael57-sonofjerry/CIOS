#include <stdbool.h>

static bool solve_linear(double a, double b, double c, double* x) {
  if (a == 0.0) return false;
  *x = (c - b) / a;
  return true;
}

int main(void) {
  double x;
  if (!solve_linear(2.0, 3.0, 7.0, &x) || x != 2.0) return 1;
  return 0;
}
