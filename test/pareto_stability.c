#include <stdbool.h>
static int pareto_rank(const int *a, const int *b, int n) {
  int dom = 0;
  for (int i = 0; i < n; i++) {
    if (a[i] < b[i]) dom--;
    if (a[i] > b[i]) dom++;
  }
  return dom;
}
bool test_pareto_stable(void) {
  int p1[] = {1,2}; int p2[] = {2,1};
  return pareto_rank(p1,p2,2) == 0;
}
