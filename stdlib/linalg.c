double det2(double a,double b,double c,double d){return a*d-b*c;}
void solve2(double a,double b,double c,double d,double e,double f,double*x,double*y){
double D=det2(a,b,c,d);*x=det2(e,b,f,d)/D;*y=det2(a,e,c,f)/D;
}
#include <stddef.h>

double cios_det3x3(const double m[3][3]) {
    (void)m;
    return 0.0;
}
