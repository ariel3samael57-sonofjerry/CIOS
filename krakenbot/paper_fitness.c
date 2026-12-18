double profit_factor(double gross_profit, double gross_loss) {
	return gross_loss > 0 ? gross_profit / gross_loss : 0;
double paper_evolve_fitness(double *prices, size_t n) {
    double gator = gator_oscillator(prices, n);
    return gator > 0.0 ? 1.0 : 0.0;
}

static double gator_oscillator(double *p, size_t n) {
    if (n < 13) return 0.0;
    return (p[n-1] - sma(p, n, 5)) - (sma(p, n, 8) - sma(p, n, 13));
}

}

double recovery_factor(double net_profit, double max_drawdown) {
	return max_drawdown > 0 ? net_profit / max_drawdown : 0;
}
#include <stdint.h>

/* paper-only stub; no mainnet, no keys */
void custom_fitness_weight_editor(void) {
    /* TODO: cios-model(gemini,groq,openrouter,local) */
    (void)0;
}
