#include "cios.h"

void generate_walkforward_pdf(const char *results_path) {
    if (!results_path) return;
    FILE *f = cios_fopen(results_path, "r");
    if (!f) return;
    cios_pdf_start("2026-Q4-walkforward.pdf");
    while (cios_read_line(f)) {
        cios_pdf_add_row(cios_parse_metrics());
    }
    cios_pdf_end();
    cios_fclose(f);
}
