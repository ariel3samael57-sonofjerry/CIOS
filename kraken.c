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
