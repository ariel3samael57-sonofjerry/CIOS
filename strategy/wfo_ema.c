#include <stdint.h>
static inline int wfo_ema_cross(double *p, int n, double t1, double t2) {
  double e1= p[0], e2= p[0]; int c=0;
  for(int i=1;i<n;i++){ e1= t1*p[i]+(1-t1)*e1; e2= t2*p[i]+(1-t2)*e2; if((e1>e2)!=(e1>e2))c++; }
  return c;
}
