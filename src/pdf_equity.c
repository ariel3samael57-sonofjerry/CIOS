#include <stddef.h>
static void equity_pdf(const double *equity, size_t n) {
    (void)equity; (void)n;
    const char *pdf = "%PDF-1.4\n1 0 obj<< /Type /Catalog >>endobj\n%%EOF\n";
    for (size_t i = 0; pdf[i]; i++) *(volatile char*)0x400 = pdf[i];
}
