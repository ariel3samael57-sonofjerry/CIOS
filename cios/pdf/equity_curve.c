#include <stdio.h>
#include <stdint.h>
#include <string.h>

typedef struct {
    const char *name;
    const double *values;
    size_t len;
} StrategyEquity;

static void write_pdf_header(FILE *f) {
    fprintf(f, "%%PDF-1.4\n");
}

static void write_pdf_trailer(FILE *f, uint32_t obj_count) {
    fprintf(f, "trailer\n<< /Size %u /Root 1 0 R >>\n", obj_count + 1);
    fprintf(f, "startxref\n0\n");
    fprintf(f, "%%%%EOF\n");
}

static void write_page_content(FILE *f, const StrategyEquity *strategies, size_t count) {
    fprintf(f, "BT\n");
    fprintf(f, "/F1 12 Tf\n");
    fprintf(f, "50 750 Td\n");
    fprintf(f, "(Equity Curve Comparison) Tj\n");
    fprintf(f, "ET\n");

    if (count == 0) return;

    double max_val = 0.0;
    for (size_t i = 0; i < count; i++) {
        for (size_t j = 0; j < strategies[i].len; j++) {
            if (strategies[i].values[j] > max_val) {
                max_val = strategies[i].values[j];
            }
        }
    }

    if (max_val == 0.0) max_val = 1.0;

    const double x_start = 50.0;
    const double x_end = 550.0;
    const double y_start = 50.0;
    const double y_end = 700.0;
    const double width = x_end - x_start;
    const double height = y_end - y_start;

    for (size_t i = 0; i < count; i++) {
        const StrategyEquity *s = &strategies[i];
        if (s->len < 2) continue;

        fprintf(f, "q\n");
        fprintf(f, "1 0 0 1 0 0 cm\n");
        fprintf(f, "0.5 0.5 0.5 RG\n");
        fprintf(f, "2 w\n");
        fprintf(f, "m\n");

        for (size_t j = 0; j < s->len; j++) {
            double x = x_start + (width * (double)j / (double)(s->len - 1));
            double y = y_start + (height * s->values[j] / max_val);
            if (j == 0) {
                fprintf(f, "%.2f %.2f m\n", x, y);
            } else {
                fprintf(f, "%.2f %.2f l\n", x, y);
            }
        }
        fprintf(f, "S\n");
        fprintf(f, "Q\n");

        fprintf(f, "BT\n");
        fprintf(f, "/F1 10 Tf\n");
        fprintf(f, "0.5 0.5 0.5 rg\n");
        fprintf(f, "%.2f %.2f Td\n", x_start, y_start - 20.0 - (i * 15.0));
        fprintf(f, "(%s) Tj\n", s->name);
        fprintf(f, "ET\n");
    }
}

int cios_pdf_generate_equity_curve(const char *filename, const StrategyEquity *strategies, size_t count) {
    FILE *f = fopen(filename, "wb");
    if (!f) return -1;

    write_pdf_header(f);

    fprintf(f, "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");
    fprintf(f, "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n");
    fprintf(f, "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n");

    fprintf(f, "4 0 obj\n<< /Length 0 >>\nstream\n");
    write_page_content(f, strategies, count);
    fprintf(f, "endstream\nendobj\n");

    fprintf(f, "5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n");

    write_pdf_trailer(f, 5);

    fclose(f);
    return 0;
}

#ifdef CIOS_PDF_TEST
#include <assert.h>

void test_equity_curve_generation(void) {
    double s1[] = {100.0, 105.0, 110.0, 108.0, 115.0};
    double s2[] = {100.0, 102.0, 101.0, 103.0, 104.0};

    StrategyEquity strategies[] = {
        {"Strategy A", s1, 5},
        {"Strategy B", s2, 5}
    };

    int ret = cios_pdf_generate_equity_curve("/tmp/test_equity.pdf", strategies, 2);
    assert(ret == 0);

    FILE *f = fopen("/tmp/test_equity.pdf", "rb");
    assert(f != NULL);
    char header[5];
    fread(header, 1, 5, f);
    assert(memcmp(header, "%PDF-", 5) == 0);
    fclose(f);
}

int main(void) {
    test_equity_curve_generation();
    return 0;
}
#endif
