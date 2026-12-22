#include "paper_fitness.h"
#include <string.h>
#include <math.h>

void paper_fitness_config_default(paper_fitness_config_t *cfg)
{
    if (!cfg) return;
    cfg->profit_factor_threshold = 1.5;
    cfg->min_trades = 10;
    cfg->max_drawdown_pct = 20.0;
}

static double calc_profit_factor(const paper_trade_stats_t *stats)
{
    if (stats->gross_loss <= 0.0) {
        return stats->gross_profit > 0.0 ? INFINITY : 0.0;
    }
    return stats->gross_profit / stats->gross_loss;
}

paper_fitness_result_t paper_fitness_evaluate(const paper_fitness_config_t *cfg,
                                               const paper_trade_stats_t *stats)
{
    paper_fitness_result_t result = {0};
    result.fitness_score = 0.0;
    result.passes_threshold = false;
    result.reject_reason = NULL;

    if (!cfg || !stats) {
        result.reject_reason = "null config or stats";
        return result;
    }

    if (stats->trade_count < (uint64_t)cfg->min_trades) {
        result.reject_reason = "insufficient trades";
        return result;
    }

    double pf = calc_profit_factor(stats);
    if (pf < cfg->profit_factor_threshold) {
        result.reject_reason = "profit factor below threshold";
        return result;
    }

    if (stats->max_drawdown > cfg->max_drawdown_pct) {
        result.reject_reason = "max drawdown exceeded";
        return result;
    }

    result.passes_threshold = true;
    result.fitness_score = pf * (stats->net_profit > 0 ? 1.0 : 0.5);
    return result;
}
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
