double paper_fitness_weight(double ret, double bench, double te) {
  if (te == 0.0) return 0.0;
  return (ret - bench) / te;
}
double paper_mo_fitness(double profit, double drawdown, double factor) {
#include <stdint.h>
double multi_objective_fitness(double profit_factor, double max_drawdown) {
    if (max_drawdown <= 0.0) return 0.0;
    return profit_factor / max_drawdown;
}


static inline double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
}

static inline double recovery_factor(double net_profit, double max_drawdown) {
    return max_drawdown > 0.0 ? net_profit / max_drawdown : 0.0;
}
  if (factor <= 0.0) factor = 1.0;
  return (profit * factor) - (drawdown * 0.5);
}
