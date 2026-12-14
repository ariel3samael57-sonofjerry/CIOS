#include "cios.h"

void kraken_backtest_csv(const struct backtest *bt, const char *path) {
    FILE *f = fopen(path, "w");
    if (!f) return;
    fprintf(f, "pnl,trades,sharpe\n");
    fprintf(f, "%f,%u,%f\n", bt->pnl, bt->trades, bt->sharpe);
    fclose(f);
}
