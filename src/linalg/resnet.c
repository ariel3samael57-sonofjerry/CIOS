#include <stdio.h>
static int solve_gvi(double *G, double *i, double *v, int n) {
  for (int k=0;k<n;k++) {
    double piv=G[k*n+k]; if (piv==0) return 0;
    for (int j=k+1;j<n;j++) G[k*n+j]/=piv;
    i[k]/=piv;
    for (int r=k+1;r<n;r++) {
      double f=G[r*n+k];
      for (int j=k;j<n;j++) G[r*n+j]-=f*G[k*n+j];
      i[r]-=f*i[k];
    }
  }
  for (int k=n-1;k>=0;k--) {
    v[k]=i[k];
    for (int j=k+1;j<n;j++) v[k]-=G[k*n+j]*v[j];
  }
  return 1;
}
int main(void){
  double G[4]={2,-1,-1,2}, ii[2]={5,5}, vv[2]={0};
  if (solve_gvi(G,ii,vv,2) && vv[0]==5.0 && vv[1]==5.0) puts("ok");
  return 0;
}
