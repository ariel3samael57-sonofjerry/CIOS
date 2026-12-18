#include <math.h>
double skynet_vec_norm(const double *v, int n){double s=0;for(int i=0;i<n;i++)s+=v[i]*v[i];return sqrt(s);}
void skynet_vec_cross(const double *a,const double *b,double *c){c[0]=a[1]*b[2]-a[2]*b[1];c[1]=a[2]*b[0]-a[0]*b[2];c[2]=a[0]*b[1]-a[1]*b[0];}
