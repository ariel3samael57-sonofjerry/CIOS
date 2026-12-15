int max_consec_wins(int *w, int n) {
  int m=0,c=0,i;
  for(i=0;i<n;i++){if(w[i]){c++;if(c>m)m=c;}else c=0;}
  return m;
}
