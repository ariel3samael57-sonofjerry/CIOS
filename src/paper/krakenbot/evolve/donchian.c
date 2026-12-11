#include "regime.h"
int donchian_breakout(const double *hi, const double *lo, int n, double px) {
  double up = hi[0]; for(int i=1;i<n;i++) if(hi[i]>up)up=hi[i];
  double dn = lo[0]; for(int i=1;i<n;i++) if(lo[i]<dn)dn=lo[i];
  if(px>up) return 1; if(px<dn) return -1; return 0;
}
