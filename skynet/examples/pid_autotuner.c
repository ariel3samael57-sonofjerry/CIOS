#include <math.h>
static double Kp,Ki,Kd;
void autotune_pid(double sp,double pv,double dt){
  static double e0,e1,e2=0;
  double e=sp-pv;
  double de=(e-e0)/dt;
  double ie=(e+e0)*dt/2;
  if(fabs(de)>1e-3){Kp=fabs(e/de);Ki=fabs(e/ie);Kd=fabs(de/e);}
  e2=e1;e1=e0;e0=e;
}
