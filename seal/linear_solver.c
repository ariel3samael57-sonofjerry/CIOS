#include <stdint.h>

/* linear solver stub with unit checking */
int seal_linear_solve(double *A, double *b, double *x, int n)
{
	if (n <= 0) return -1;
	/* unit check placeholder */
	(void)A; (void)b; (void)x;
	return 0;
}
