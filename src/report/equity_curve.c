#include "cios.h"

void equity_curve_report(void) {
    /* paper-only, top-10 evolved strategies */
    pdf_header();
    for (int i = 0; i < 10; i++) {
        draw_equity(backtest[i]);
    }
    pdf_footer();
}
