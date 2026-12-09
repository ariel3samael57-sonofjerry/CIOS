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
