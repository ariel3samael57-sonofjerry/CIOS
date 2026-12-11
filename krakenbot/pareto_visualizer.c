int krakenbot_pareto_front(int objs[][2], int n) {
  int i, j, front = 0;
  for (i = 0; i < n; i++) for (j = 0; j < n; j++)
    if (objs[j][0] <= objs[i][0] && objs[j][1] <= objs[i][1] && (objs[j][0] < objs[i][0] || objs[j][1] < objs[i][1])) goto next;
    front++; next:;
  return front;
}
