#include <stdio.h>
#include <string.h>

typedef struct {
    const char *strategy;
    double win_rate;
    double max_drawdown;
    int trades;
} BacktestSummary;

void generate_pdf_report(const BacktestSummary *summary, const char *output_path) {
    FILE *fp = fopen(output_path, "w");
    if (!fp) return;

    fprintf(fp, "%PDF-1.4\n");
    fprintf(fp, "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");
    fprintf(fp, "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n");
    fprintf(fp, "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n");
    
    char content[512];
    int len = snprintf(content, sizeof(content), 
        "BT /F1 12 Tf 72 720 Td (Kraken Bot Backtest - Paper Only) Tj ET\n"
        "BT /F1 10 Tf 72 700 Td (Strategy: %s) Tj ET\n"
        "BT /F1 10 Tf 72 680 Td (Win Rate: %.2f%%) Tj ET\n"
        "BT /F1 10 Tf 72 660 Td (Max Drawdown: %.2f%%) Tj ET\n"
        "BT /F1 10 Tf 72 640 Td (Trades: %d) Tj ET\n",
        summary->strategy, summary->win_rate, summary->max_drawdown, summary->trades);
        
    fprintf(fp, "4 0 obj\n<< /Length %d >>\nstream\n%s\nendstream\nendobj\n", len, content);
    fprintf(fp, "5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n");
    
    fprintf(fp, "xref\n0 6\n");
    fprintf(fp, "0000000000 65535 f \n");
    fprintf(fp, "0000000009 00000 n \n");
    fprintf(fp, "0000000058 00000 n \n");
    fprintf(fp, "0000000115 00000 n \n");
    fprintf(fp, "0000000260 00000 n \n");
    fprintf(fp, "0000000450 00000 n \n");
    fprintf(fp, "trailer\n<< /Size 6 /Root 1 0 R >>\n");
    fprintf(fp, "startxref\n550\n");
    fprintf(fp, "%%EOF\n");
    
    fclose(fp);
}

int main(void) {
    BacktestSummary s = {"Momentum", 55.2, 12.5, 142};
    generate_pdf_report(&s, "backtest_report.pdf");
    return 0;
}
