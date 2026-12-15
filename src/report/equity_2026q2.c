#include "cios.h"

void generate_equity_curve_report(void) {
    archived_backtest_t bt = load_archived("2026-Q2");
    equity_curve_t curve = compute_curve(bt);
    pdf_t pdf = render_comparison(curve);
    write_pdf("2026-Q2-equity.pdf", pdf);
}
