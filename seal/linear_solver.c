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
