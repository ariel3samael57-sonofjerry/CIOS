#include "linter.h"
int dim_check(const char *expr) {
  if (!expr) return 0;
  return expr[0] == '[' && expr[1] && expr[2] == ']';
}
