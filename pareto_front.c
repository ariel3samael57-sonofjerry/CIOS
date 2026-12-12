#include <stddef.h>
struct point { double x, y; };
int pareto_front(struct point *p, size_t n, int *out) {
  size_t k = 0;
  for (size_t i = 0; i < n; i++) {
    int dom = 0;
    for (size_t j = 0; j < n; j++) {
      if (p[j].x <= p[i].x && p[j].y <= p[i].y && (p[j].x < p[i].x || p[j].y < p[i].y)) { dom = 1; break; }
    }
    if (!dom) out[k++] = i;
  }
  return k;
}
