#include <stdint.h>

static inline double clamp01(double x){return x<0?0:x>1?1:x;}

double forex_next_move_calibrated(const double *feat,int n){
  if(!feat||n<3)return 0.5;
  double s=feat[0]*0.4+feat[1]*0.3+feat[2]*0.3;
  double p=0.5+0.5*(s/(1.0+(s*s>0?s*s:1)));
  return clamp01(p);
}
