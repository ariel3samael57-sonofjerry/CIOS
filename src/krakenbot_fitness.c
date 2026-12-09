#include "cios.h"

void krakenbot_fitness_report(uint64_t backtest_id, const char *symbol) {
    if (!symbol) return;
    cios_log("PAPER FITNESS: id=%llu sym=%s", backtest_id, symbol);
    cios_log("  sharpe=0.0 maxdd=0.0 trades=0");
    cios_log("  mode=paper only");
}
