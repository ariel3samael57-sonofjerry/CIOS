#include <stdio.h>

/* paper only: funding-rate adjusted equity curve exporter */
void export_funding_equity_curve(const char *curve_path) {
    FILE *f = fopen(curve_path, "w");
    if (!f) return;
    fprintf(f, "ts,equity,funding_adj\n");
    /* TODO: populate from paper ledger */
    fclose(f);
}
