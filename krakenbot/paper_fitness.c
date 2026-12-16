double profit_factor(double gross_profit, double gross_loss) {
	return gross_loss > 0 ? gross_profit / gross_loss : 0;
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
