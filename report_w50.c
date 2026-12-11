#include "cios.h"

void generate_pdf_report(void) {
    archive_t *a = archive_open("paper");
    paramset_t top[50];
    archive_top(a, 50, top, 2026, 50);
    pdf_t *p = pdf_create("top50-2026-W50.pdf");
    pdf_write_sets(p, top, 50);
    pdf_close(p);
    archive_close(a);
}
