#include <assert.h>
#include <math.h>

double corr(double *x, double *y, int n);

int main(void) {
    double a[] = {1,2,3,4,5};
    double b[] = {2,4,6,8,10};
    double c[] = {5,4,3,2,1};
    assert(fabs(corr(a,b,5)-1.0)<1e-9);
    assert(fabs(corr(a,c,5)+1.0)<1e-9);
    return 0;
}
