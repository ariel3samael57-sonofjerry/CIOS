void plot_pareto_3obj(int n, const float o[][3]) {
  for (int i = 0; i < n; i++) {
    int dom = 0;
    for (int j = 0; j < n; j++) {
      if (j == i) continue;
      if (o[j][0] <= o[i][0] && o[j][1] <= o[i][1] && o[j][2] <= o[i][2]) { dom = 1; break; }
    }
    if (!dom) {
      for (int k = 0; k < 40; k++) putchar((k < (int)(o[i][0]*10)) ? '#' : ' ');
      putchar('\n');
    }
  }
}

#include "cios.h"

void generate_pareto_front(void) {
    /* paper multi-objective evolve viz */
}
