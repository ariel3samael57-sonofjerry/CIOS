void pareto_vis(double (*pts)[3], int n, int *front) {
  for (int i = 0; i < n; i++) {
    front[i] = 1;
    for (int j = 0; j < n; j++) {
      if (i == j) continue;
      if (pts[j][0] <= pts[i][0] && pts[j][1] <= pts[i][1] && pts[j][2] <= pts[i][2] &&
          (pts[j][0] < pts[i][0] || pts[j][1] < pts[i][1] || pts[j][2] < pts[i][2])) {
        front[i] = 0; break;
      }
    }
  }
}
