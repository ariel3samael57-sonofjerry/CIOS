#include <assert.h>
static double corr(const double *x, const double *y, int n) {
    double sx=0,sy=0,sxx=0,syy=0,sxy=0;
    for(int i=0;i<n;i++){sx+=x[i];sy+=y[i];sxx+=x[i]*x[i];syy+=y[i]*y[i];sxy+=x[i]*y[i];}
    double d=n*sxx-sx*sx; if(d==0)return 0; return (n*sxy-sx*sy)/d;
}
int main(void){
    double a[3]={1,2,3},b[3]={1,2,3},c[3]={3,2,1};
    assert(corr(a,b,3)>0.99);
    assert(corr(a,c,3)<-0.99);
    return 0;
}
