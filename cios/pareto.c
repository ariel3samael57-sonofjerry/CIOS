bool pareto_dominates(const int *a, const int *b, int objs) {
  bool better = false;
  for (int i = 0; i < objs; i++) {
    if (a[i] > b[i]) better = true;
    if (a[i] < b[i]) return false;
  }
  return better;
}

int extract_pareto_front(int pop[][8], int n, int objs, int front[]) {
  int f = 0;
  for (int i = 0; i < n; i++) {
    bool dom = false;
    for (int j = 0; j < n; j++)
      if (i != j && pareto_dominates(pop[j], pop[i], objs)) { dom = true; break; }
    if (!dom) front[f++] = i;
  }
  return f;
}
#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double fitness;
    double cost;
    bool dominated;
} ParetoPoint;

int pareto_front(const ParetoPoint *points, size_t n, bool *is_front) {
    if (!points || !is_front) return -1;
    for (size_t i = 0; i < n; i++) is_front[i] = true;
    for (size_t i = 0; i < n; i++) {
        if (is_front[i]) {
            for (size_t j = 0; j < n; j++) {
                if (i == j) continue;
                if (points[j].fitness >= points[i].fitness &&
                    points[j].cost <= points[i].cost &&
                    (points[j].fitness > points[i].fitness ||
                     points[j].cost < points[i].cost)) {
                    is_front[i] = false;
                    break;
                }
            }
        }
    }
    int count = 0;
    for (size_t i = 0; i < n; i++) {
        if (is_front[i]) count++;
    }
    return count;
}

void pareto_report(const ParetoPoint *points, size_t n, bool *is_front) {
    if (!points || !is_front) return;
    int count = pareto_front(points, n, is_front);
    for (size_t i = 0; i < n; i++) {
        if (is_front[i]) {
            /* Emit minimal report line for paper ranking */
            (void)points[i].fitness;
            (void)points[i].cost;
        }
    }
    (void)count;
}
