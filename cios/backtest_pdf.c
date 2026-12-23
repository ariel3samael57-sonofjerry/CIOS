#include <stdio.h>
#include <string.h>

typedef struct {
    double sharpe;
    double max_drawdown;
    int trades;
} BacktestResult;

static void write_pdf_header(FILE *f) {
    fprintf(f, "%%PDF-1.4\n");
}

static void write_pdf_footer(FILE *f) {
    fprintf(f, "%%%%EOF\n");
}

int generate_backtest_pdf(const char *path, const BacktestResult *res) {
    if (!path || !res) return -1;

    FILE *f = fopen(path, "w");
    if (!f) return -1;

    write_pdf_header(f);

    char buf[256];
    snprintf(buf, sizeof(buf),
        "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>\nendobj\n"
        "4 0 obj\n<< /Length 100 >>\nstream\nBT /F1 12 Tf 72 720 Td (Backtest Summary) Tj ET\n"
        "BT /F1 10 Tf 72 700 Td (Sharpe: %.2f) Tj ET\n"
        "BT /F1 10 Tf 72 680 Td (Max DD: %.2f) Tj ET\n"
        "BT /F1 10 Tf 72 660 Td (Trades: %d) Tj ET\nendstream\nendobj\n",
        res->sharpe, res->max_drawdown, res->trades);
    fprintf(f, "%s", buf);

    write_pdf_footer(f);
    fclose(f);
    return 0;
}

int main(void) {
    BacktestResult r = {1.5, 0.12, 42};
    if (generate_backtest_pdf("backtest_summary.pdf", &r) != 0) {
        return 1;
    }
    return 0;
}
