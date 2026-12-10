/* paper-only fib retrace */
static double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

void fib_retrace(double high, double low, double *out, int n)
{
	if (n > 7) n = 7;
	double range = high - low;
	for (int i = 0; i < n; i++)
		out[i] = high - range * fib_levels[i];
}
