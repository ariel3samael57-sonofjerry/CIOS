#include "cios.h"

void export_equity_csv(const char *date, double equity) {
    char buf[64];
    cios_snprintf(buf, sizeof(buf), "%s,%.2f\n", date, equity);
    cios_write_file("paper_equity.csv", buf, cios_strlen(buf));
}
