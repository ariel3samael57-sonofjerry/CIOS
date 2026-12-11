typedef struct { int x, y; } point;
int pareto_front(point *p, int n, int *out) {
  int k = 0;
  for (int i = 0; i < n; i++) {
    int dom = 0;
    for (int j = 0; j < n; j++)
      if ((p[j].x < p[i].x && p[j].y <= p[i].y) ||
          (p[j].x <= p[i].x && p[j].y < p[i].y)) { dom=1; break; }
    if (!dom) out[k++] = i;
  }
  return k;
}
#include <stddef.h>

/* Pareto-front stub for paper fitness (multi-objective) */
void pareto_optimize(void *front, size_t n) {
    (void)front;
    (void)n;
}
