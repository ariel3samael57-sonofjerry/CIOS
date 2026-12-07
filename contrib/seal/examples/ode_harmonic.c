/* SEAL ODE integrator (RK4, step-size param, final t reported) */
#include <math.h>
static void harm(double t, const double *y, double *dy) {
  dy[0] = y[1]; dy[1] = -y[0];
}
void seal_ode_rk4(double *y, double *t, double dt, int steps) {
  double k1[2],k2[2],k3[2],k4[2],yt[2];
  for(int i=0;i<steps;i++){
    harm(*t,y,k1);
    yt[0]=y[0]+dt*k1[0]/2; yt[1]=y[1]+dt*k1[1]/2;
    harm(*t+dt/2,yt,k2);
    yt[0]=y[0]+dt*k2[0]/2; yt[1]=y[1]+dt*k2[1]/2;
    harm(*t+dt/2,yt,k3);
    yt[0]=y[0]+dt*k3[0]; yt[1]=y[1]+dt*k3[1];
    harm(*t+dt,yt,k4);
    y[0]+=(dt/6)*(k1[0]+2*k2[0]+2*k3[0]+k4[0]);
    y[1]+=(dt/6)*(k1[1]+2*k2[1]+2*k3[1]+k4[1]);
    *t+=dt;
  }
}
/* test vector: y0=1, v0=0 -> cos(t) tol 1e-9 */
