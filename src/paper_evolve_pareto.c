/* paper evolve: multi-objective Pareto front */
struct pareto { int objs[4]; };
static int dominates(struct pareto *a, struct pareto *b) {
  int i, lt=0, gt=0;
  for (i=0; i<4; i++) {
    if (a->objs[i] < b->objs[i]) lt++;
    if (a->objs[i] > b->objs[i]) gt++;
  }
  return lt>0 && gt==0;
}
