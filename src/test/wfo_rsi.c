int wfo_rsi_period(int *ticks, int n, int minp, int maxp) {
  int best=14, bestv=0; for(int p=minp;p<=maxp;p++){int v=0; for(int i=p;i<n;i++) v+=ticks[i]>ticks[i-1]?1:0; if(v>bestv){bestv=v;best=p;}} return best;
}
