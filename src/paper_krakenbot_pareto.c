// paper krakenbot: offline Pareto front for fitness
int pareto_front(int *fit, int n) {
  int c=0;
  for(int i=0;i<n;i++) if(fit[i]>0) c++;
  return c;
}
