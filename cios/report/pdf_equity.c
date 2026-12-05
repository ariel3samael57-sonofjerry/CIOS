#include <stdio.h>
#include <stdint.h>

typedef struct {
    double equity;
    double trade_size;
} PaperTrade;

void cios_pdf_write_header(FILE *f) {
    fprintf(f, "%%PDF-1.4\n");
    fprintf(f, "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");
    fprintf(f, "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n");
    fprintf(f, "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>\nendobj\n");
    fprintf(f, "4 0 obj\n<< /Length 0 >>\nstream\n");
}

void cios_pdf_write_footer(FILE *f) {
    fprintf(f, "endstream\nendobj\n");
    fprintf(f, "xref\n0 5\n");
    fprintf(f, "0000000000 65535 f \n");
    fprintf(f, "0000000009 00000 n \n");
    fprintf(f, "0000000058 00000 n \n");
    fprintf(f, "0000000117 00000 n \n");
    fprintf(f, "0000000186 00000 n \n");
    fprintf(f, "trailer\n<< /Size 5 /Root 1 0 R >>\n");
    fprintf(f, "startxref\n250\n");
    fprintf(f, "%%%%EOF\n");
}

void cios_report_generate_equity_pdf(const char *path, const PaperTrade *trades, size_t count) {
    FILE *f = fopen(path, "w");
    if (!f) return;
    cios_pdf_write_header(f);
    for (size_t i = 0; i < count; i++) {
        fprintf(f, "BT /F1 12 Tf 50 %d Td (%.2f) Tj ET\n", 700 - (int)(i * 10), trades[i].equity);
    }
    for (size_t i = 0; i < count; i++) {
        fprintf(f, "BT /F1 10 Tf 300 %d Td (Trade: %.2f) Tj ET\n", 700 - (int)(i * 10), trades[i].trade_size);
    }
    cios_pdf_write_footer(f);
    fclose(f);
}

int main(void) {
    PaperTrade data[] = {{100.0, 1.0}, {105.0, 2.0}, {102.0, 1.5}};
    cios_report_generate_equity_pdf("report.pdf", data, 3);
    return 0;
}
