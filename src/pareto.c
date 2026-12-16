#include <stdbool.h>
#include <stdbool.h>

struct point { int x, y; };

bool dominates(struct point a, struct point b) {
    return a.x <= b.x && a.y <= b.y && (a.x < b.x || a.y < b.y);
}

int pareto_front(struct point *pts, int n, int *front) {
    int k = 0;
    for (int i = 0; i < n; i++) {
        bool dom = false;
        for (int j = 0; j < n; j++) if (dominates(pts[j], pts[i])) { dom = true; break; }
        if (!dom) front[k++] = i;
    }
    return k;
}


bool pareto_dominates(const int a[3], const int b[3]) {
    bool better = false;
    for (int i = 0; i < 3; i++) {
        if (a[i] > b[i]) better = true;
        if (a[i] < b[i]) return false;
    }
    return better;
}

void pareto_front(const int pop[][3], int n, bool front[]) {
    for (int i = 0; i < n; i++) {
        front[i] = true;
        for (int j = 0; j < n; j++) {
            if (pareto_dominates(pop[j], pop[i])) { front[i] = false; break; }
        }
    }
}
int pareto_front(int (*c)[2], int n, int *out) {
  int k=0; for(int i=0;i<n;i++){int dom=0;for(int j=0;j<n;j++)if((c[j][0]<=c[i][0]&&c[j][1]<=c[i][1])&&(c[j][0]<c[i][0]||c[j][1]<c[i][1])){dom=1;break;}if(!dom)out[k++]=i;}return k;
}
void pareto_summary(int n, double *objs, int *front) {
  for (int i = 0; i < n; i++) front[i] = 1;
  for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++)
      if (objs[2*j] <= objs[2*i] && objs[2*j+1] <= objs[2*i+1] && (objs[2*j] < objs[2*i] || objs[2*j+1] < objs[2*i+1]))
        front[i] = 0;
}
#include <stddef.h>
struct point { double sharpe, dd; };
int pareto(struct point *p, size_t n) {
  int front = 0;
  for (size_t i = 0; i < n; i++) {
    int dom = 0;
    for (size_t j = 0; j < n; j++)
      if (p[j].sharpe >= p[i].sharpe && p[j].dd <= p[i].dd && (j != i)) dom = 1;
    if (!dom) front++;
  }
  return front;
}
#include <stddef.h>
int pareto_rank(const int *objs, size_t n, int *front) {
    if (!objs || !front || n == 0) return 0;
    int rank = 0;
    for (size_t i = 0; i < n; ++i) {
        int dominated = 0;
        for (size_t j = 0; j < n; ++j) {
            if (objs[j] < objs[i]) { dominated = 1; break; }
        }
        if (!dominated) front[rank++] = (int)i;
    }
    return rank;
}
typedef struct { int o[2]; } pt;
void pareto_front(pt *p, int n, int *f) {
 for(int i=0;i<n;i++)f[i]=1;
 for(int i=0;i<n;i++)for(int j=0;j<n;j++)
  if(i!=j&&p[j].o[0]<=p[i].o[0]&&p[j].o[1]<=p[i].o[1])f[i]=0;
}
#include <stdbool.h>

void pareto_front(const double *sharpe, const double *pf, int n, bool *front) {
    for (int i = 0; i < n; i++) {
        front[i] = true;
        for (int j = 0; j < n; j++) {
            if (i == j) continue;
            if (sharpe[j] >= sharpe[i] && pf[j] >= pf[i]) {
                if (sharpe[j] > sharpe[i] || pf[j] > pf[i]) {
                    front[i] = false;
                    break;
                }
            }
        }
    }
}
