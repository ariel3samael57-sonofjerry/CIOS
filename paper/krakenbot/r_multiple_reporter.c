#include <stdio.h>
void report_r_multiple_distribution(double *rs, int n) {
    for (int i = 0; i < n; i++) {
        int bin = (int)(rs[i] + 5);
        if (bin < 0) bin = 0;
        if (bin > 10) bin = 10;
        printf("R%d: %f\n", bin - 5, rs[i]);
    }
}
