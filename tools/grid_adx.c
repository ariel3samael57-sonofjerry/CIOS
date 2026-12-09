void grid_adx_paper(double adx[], int n) {
  for (double t=20; t<=30; t+=2) {
    for (double f=10; f<=20; f+=2) {
      int sig=0;
      for(int i=0;i<n;i++) if(adx[i]>t) sig++;
      (void)sig; /* paper backtest only */
    }
  }
}
