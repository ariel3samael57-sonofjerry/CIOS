#include <stdio.h>
static int coint_filter(double x[], double y[], int n) {
    double sum=0, sumx=0, sumy=0;
    for(int i=0;i<n;i++){sum+=x[i]*y[i];sumx+=x[i]*x[i];sumy+=y[i]*y[i];}
    return (sum*sum > 0.8*sumx*sumy) ? 1 : 0;
}
int main(void){double b[]={1,2,3},e[]={2,4,6};puts(coint_filter(b,e,3)?"trade":"skip");return 0;}
