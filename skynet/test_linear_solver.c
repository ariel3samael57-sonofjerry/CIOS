#include <stdio.h>

static int solve_2x2(double a, double b, double c, double d, double y1, double y2, double *x1, double *x2) {
    double det = a*d - b*c;
    if (det == 0.0) return 0;
    *x1 = (d*y1 - b*y2) / det;
    *x2 = (a*y2 - c*y1) / det;
    return 1;
}

int main(void) {
    double x1, x2;
    if (solve_2x2(2,1,1,2, 5,6, &x1, &x2)) {
        printf("%f %f\n", x1, x2);
    }
    return 0;
}
