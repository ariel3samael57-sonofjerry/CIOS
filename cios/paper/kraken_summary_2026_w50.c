#include <stdio.h>
#include <string.h>

typedef struct {
    const char *symbol;
    double entry_price;
    double exit_price;
    double pnl;
} Trade;

static const Trade trades[] = {
    {"BTC/USD", 42000.0, 42500.0, 500.0},
    {"ETH/USD", 2100.0, 2150.0, 50.0},
    {"SOL/USD", 100.0, 105.0, 5.0}
};

int main(void) {
    FILE *fp = fopen("kraken_summary_2026_w50.pdf", "w");
    if (!fp) return 1;

    fprintf(fp, "%%PDF-1.4\n");
    fprintf(fp, "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");
    fprintf(fp, "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n");
    fprintf(fp, "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n");
    
    char content[1024];
    int len = 0;
    len += sprintf(content + len, "BT /F1 12 Tf 50 750 Td (Kraken Paper Summary 2026-W50) Tj ET\n");
    len += sprintf(content + len, "BT /F1 10 Tf 50 730 Td (Total PnL: %.2f) Tj ET\n", 555.0);
    
    for (size_t i = 0; i < sizeof(trades)/sizeof(Trade); i++) {
        len += sprintf(content + len, "BT /F1 10 Tf 50 %d Td (%s: %.2f -> %.2f, PnL: %.2f) Tj ET\n", 
                       710 - (int)(i * 20), 
                       trades[i].symbol, 
                       trades[i].entry_price, 
                       trades[i].exit_price, 
                       trades[i].pnl);
    }

    fprintf(fp, "4 0 obj\n<< /Length %d >>\nstream\n%sendstream\nendobj\n", len, content);
    fprintf(fp, "5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n");
    fprintf(fp, "xref\n0 6\n0000000000 65535 f \n");
    fprintf(fp, "trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n0\n%%%%EOF\n");

    fclose(fp);
    return 0;
}
