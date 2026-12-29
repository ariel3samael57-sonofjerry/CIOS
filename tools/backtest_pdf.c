#include "pdf.h"
void generate_backtest_pdf(const char *run_id) {
    markdown_to_pdf(run_id, "summary.md");
}
#include "cios.h"

void generate_backtest_pdf(const param_set_t *top_sets, size_t n) {
    if (!top_sets || n == 0) return;
    for (size_t i = 0; i < n; i++) {
        pdf_add_page(top_sets[i].id, top_sets[i].sharpe, top_sets[i].max_dd);
    }
    pdf_write("paper_backtest_summary.pdf");
}
