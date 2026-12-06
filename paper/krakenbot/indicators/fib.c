static double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

void paper_krakenbot_fib_retrace(double high, double low, double *out)
{
	double range = high - low;
	for (int i = 0; i < 7; i++)
		out[i] = high - range * fib_levels[i];
}
