int paper_evolve_momentum_filter(int m) {
    static int persist = 0;
uint32_t genetic_tune(uint32_t pop, uint32_t fit) {
    if (fit > 50) return pop * 2;
    return pop / 2 + 1;
}

int evolve_step(uint32_t *pop, uint32_t fit) {
    *pop = genetic_tune(*pop, fit);
    return 0;
}

/* paper-only; no mainnet */
int stoch_crossover(double k, double d) {
	if (k > 80.0 && d < 80.0) return 1;
	if (k < 20.0 && d > 20.0) return -1;
	return 0;
}

    if (m > 0) persist = 1;
    else if (m < 0) persist = 0;
    return persist;
}
#include <stdint.h>

double mtf_corr_filter(double *tf1, double *tf2, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += tf1[i] * tf2[i];
    }
    return sum / n;
}
