#ifndef KRAKENBOT_PAPER_FITNESS_H
#define KRAKENBOT_PAPER_FITNESS_H

#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double profit_factor_threshold;
    double min_trades;
    double max_drawdown_pct;
} paper_fitness_config_t;

typedef struct {
    double gross_profit;
    double gross_loss;
    uint64_t trade_count;
    double max_drawdown;
    double net_profit;
} paper_trade_stats_t;

typedef struct {
    double fitness_score;
    bool passes_threshold;
    const char *reject_reason;
} paper_fitness_result_t;

void paper_fitness_config_default(paper_fitness_config_t *cfg);
paper_fitness_result_t paper_fitness_evaluate(const paper_fitness_config_t *cfg,
                                               const paper_trade_stats_t *stats);

#endif
