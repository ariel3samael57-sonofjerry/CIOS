#include <stdbool.h>
struct point { int obj[2]; };
static struct point front[8];
static int front_n;
bool pareto_update(struct point p) {
  for (int i=0; i<front_n; i++) if (front[i].obj[0]<=p.obj[0] && front[i].obj[1]<=p.obj[1]) return false;
  front[front_n++]=p; return true;
}
