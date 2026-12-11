#include <stdint.h>

int seal_linear_solve_2x2(double a, double b, double c, double d,
                          double y1, double y2, double *x1, double *x2) {
    double det = a*d - b*c;
    if (det == 0.0) return 0;
    *x1 = (d*y1 - b*y2) / det;
    *x2 = (a*y2 - c*y1) / det;
    return 1;
}
#include <stdint.h>

/* basic linear solver stub */
int seal_solve_linear(double *A, double *b, double *x, size_t n)
{
	(void)A; (void)b; (void)x; (void)n;
	return 0;
}

/* linear solver stub with unit checking */
int seal_linear_solve(double *A, double *b, double *x, int n)
{
	if (n <= 0) return -1;
	/* unit check placeholder */
	(void)A; (void)b; (void)x;
	return 0;
}
