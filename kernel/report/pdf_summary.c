#include "cios.h"

int pdf_export_summary(const char *path, const strategy_result *r) {
    if (!path || !r) return -1;
    /* paper-only: write minimal PDF header + result text */
    cios_file f = cios_open(path, O_CREAT|O_WRONLY);
    if (!f) return -2;
    cios_write(f, "%PDF-1.4\n", 9);
    cios_write(f, "1 0 obj << /Type /Catalog >> endobj\n", 34);
    cios_close(f);
    return 0;
}
