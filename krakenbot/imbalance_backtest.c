#include <stdio.h>
static double imbalance(double bids, double asks) { return (bids - asks) / (bids + asks); }
int main(void) {
    double b=100.0, a=90.0;
    printf("imbalance: %f\n", imbalance(b, a));
    return 0;
}
