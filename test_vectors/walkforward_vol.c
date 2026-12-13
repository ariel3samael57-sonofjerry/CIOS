#include <stdint.h>
static double vol_target(double* rets, int n, double target) {
    double sum=0, sq=0; for(int i=0;i<n;i++){sum+=rets[i];sq+=rets[i]*rets[i];}
    double vol = (n>1) ? __builtin_sqrt(sq/n - (sum/n)*(sum/n)) : 0.0;
    return (vol>0) ? target/vol : 0.0;
}
int main(void){ double r[]={0.01,-0.02,0.015}; return (int)(vol_target(r,3,0.1)*100); }
