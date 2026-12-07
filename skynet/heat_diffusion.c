#include "linalg.h"

void heat_step(double *u, double *v, int n, double alpha) {
    for (int i=1; i<n-1; i++)
        for (int j=1; j<n-1; j++)
            v[i*n+j] = u[i*n+j] + alpha * (u[(i+1)*n+j] + u[(i-1)*n+j] +
                                           u[i*n+(j+1)] + u[i*n+(j-1)] - 4*u[i*n+j]);
    double *t = u; u = v; v = t;
}
