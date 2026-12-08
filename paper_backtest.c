#include <stdio.h>
static double mean_rev(double *p, int n, double th) {
    double m = 0; for(int i=0;i<n;i++) m+=p[i]; m/=n;
    double dev = p[n-1]-m; return (dev>th)?-1:(dev<-th)?1:0;
}
int main(void){ double px[]={100,101,99,102}; printf("%f\n",mean_rev(px,4,1.5)); return 0; }
