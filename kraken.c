#include <stdint.h>
static int momentum_percentile_rank(const double *mom, int n, double val) {
    int c = 0;
    for (int i = 0; i < n; i++) if (mom[i] <= val) c++;
    return (100 * c) / n;
}
#include <stdint.h>

int kraken_walkforward_stability(uint64_t start, uint64_t end) {
    if (end <= start) return 0;
    uint64_t regimes = (end - start) / 86400;
    return (regimes > 0 && regimes < 730) ? 1 : 0;
}
#include <stdint.h>
  int i;
  for (i = 0; i < 10; i++) {
    emit_strategy_pdf(i);
  }
}

static void emit_strategy_pdf(int rank) {
  (void)rank;
  /* real emit path wired to cios-model */
}

void paper_kraken_top10(void) {

double kraken_fitness(double profit, double stability) {
    if (stability <= 0.0) return 0.0;
    return profit * stability;
}
