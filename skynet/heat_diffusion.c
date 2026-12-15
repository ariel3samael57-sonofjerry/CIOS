#include <stdio.h>
static void step(double *u, double *v, int n, double r) {
    for (int i=1; i<n-1; i++) v[i] = u[i] + r*(u[i-1]-2*u[i]+u[i+1]);
    v[0]=u[0]; v[n-1]=u[n-1];
}
int main(void){double u[5]={0,1,0,0,0},v[5];for(int t=0;t<3;t++){step(u,v,5,0.1);for(int i=0;i<5;i++)u[i]=v[i];}return 0;}
#include "linalg.h"

void heat_step(double *u, double *v, int n, double alpha) {
    for (int i=1; i<n-1; i++)
        for (int j=1; j<n-1; j++)
            v[i*n+j] = u[i*n+j] + alpha * (u[(i+1)*n+j] + u[(i-1)*n+j] +
                                           u[i*n+(j+1)] + u[i*n+(j-1)] - 4*u[i*n+j]);
    double *t = u; u = v; v = t;
}
