#include <stdio.h>
int adx_walkforward_paper(double *adx, double thresh, int n) {
    int wins = 0;
    for (int i = 1; i < n; i++) if (adx[i] > thresh && adx[i-1] <= thresh) wins++;
    return wins;
}
int main(void) {
    double a[] = {10,25,30,20};
    printf("%d\n", adx_walkforward_paper(a, 20, 4));
    return 0;
}
