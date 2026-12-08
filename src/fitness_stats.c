#include <math.h>
double kurtosis(double* x, int n) { double m=0,s=0,k=0; for(int i=0;i<n;i++)m+=x[i]; m/=n; for(int i=0;i<n;i++){double d=x[i]-m;s+=d*d;k+=d*d*d*d;} return (k/n)/(s*s/(n*n))-3; }
double skewness(double* x, int n) { double m=0,s=0,sk=0; for(int i=0;i<n;i++)m+=x[i]; m/=n; for(int i=0;i<n;i++){double d=x[i]-m;s+=d*d;sk+=d*d*d;} return (sk/n)/pow(s/n,1.5); }
